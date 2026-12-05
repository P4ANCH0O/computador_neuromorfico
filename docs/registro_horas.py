#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Registro de horas del proyecto: calcula las horas por dia y por semana.

Junta tres fuentes y escribe las tablas en docs/registro_horas.md, entre las
marcas <!-- horas:inicio --> y <!-- horas:fin -->:

  1. ActivityWatch (http://localhost:5600, desde el 2026-10-03): el tiempo con
     el PC en uso (no AFK) en ventanas del proyecto, clasificadas por su titulo
     con las expresiones DESARROLLO e INVESTIGACION de abajo.
  2. Los commits de este repo: cada commit cuenta como trabajo durante los
     MARGEN_MIN minutos anteriores.
  3. EVIDENCIA_MANUAL: los tramos anteriores a ActivityWatch que quedaron
     anotados en la bitacora (horas de capturas, intentos de instalacion).

Cada dia es una jornada de 06:00 a 06:00 (JORNADA_H), para que el trabajo de
madrugada cuente en el dia en que empezo. Para cada dia da dos cifras:
  - activo: tiempo medido con el PC en uso en ventanas del proyecto (solo
    ActivityWatch). Es un minimo: no cuenta el trabajo con las manos en la
    placa ni las esperas mientras Claude Code trabaja.
  - sesion: duracion de los bloques de trabajo, uniendo toda la evidencia y
    partiendo el bloque cuando hay mas de PAUSA_MIN minutos sin evidencia.

Uso, desde la raiz del repo (solo biblioteca estandar de Python 3):
    python3 docs/registro_horas.py            # actualiza docs/registro_horas.md
    python3 docs/registro_horas.py --json     # imprime los datos en JSON
"""

import collections
import datetime as dt
import json
import os
import re
import subprocess
import sys
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(AQUI)
MD = os.path.join(AQUI, 'registro_horas.md')
AW = 'http://localhost:5600/api/0'
AW_INICIO = '2026-10-03T21:21:00+00:00'   # primer evento guardado por ActivityWatch
FIN = '2027-12-31T00:00:00+00:00'

MARGEN_MIN = 30   # trabajo que se asume antes de cada commit
PAUSA_MIN = 30    # mas de esto sin evidencia parte la sesion
MIN_EVENTO_S = 60 # una ventana vista menos que esto (un Alt+Tab) no alarga la sesion
JORNADA_H = 6     # la jornada va de 06:00 a 06:00: la madrugada cuenta en el dia anterior

# Ventanas del proyecto, por titulo (o por aplicacion, en MounRiver Studio).
# Las terminales de Claude Code llevan el tema de la conversacion en el titulo.
DESARROLLO = re.compile(
    r'(?i)computador[_ ]neuromorf|ch32|ch23v|wch-?link|mounriver|clock code|tests con clk|'
    r'conexiones de pines|esquema_logico|esquema l[oó]gico|schemdraw|openocd|picocom|ttyacm|'
    r'recopilatorio_relojes|glosario_siglas|relojes-hsi|neu_projects|clk_projects|~/embedded')
INVESTIGACION = re.compile(
    r'(?i)neuromorph|neuromórf|neuromorf|spiking|spinnaker|loihi|truenorth|\bsnn\b|'
    r'leaky integrate|reloj de tiempo real|real time clock|\brtc\b|ds3231|1705\.06963|2510\.06721')

# Antes de ActivityWatch solo hay commits. Estos tramos salen de la bitacora.
EVIDENCIA_MANUAL = [
    ('2026-09-25 23:17', '2026-09-26 01:11',
     'instalación de MRS2: intento a las 23:17 (bitácora) hasta los primeros commits'),
    ('2026-10-03 16:18', '2026-10-03 16:57',
     'capturas de MRS2 de las 16:18 y las 16:57 (bitácora)'),
    ('2026-12-03 22:43', '2026-12-03 23:20',
     'prueba de la conexión entre placas por voz con Jarvis (bitácora del 2026-12-03)'),
    ('2026-12-04 02:01', '2026-12-04 02:30',
     'cable de vuelta B → A arreglado y probado, notas y commit (bitácora del 2026-12-03)'),
]

# Partes del proyecto, para la carta Gantt y la tabla de avance:
# (seccion, parte, inicio, fin, estado, que falta o donde esta). Fechas de la bitacora.
PARTES = [
    ('Entorno', 'MRS2, toolchain, WCH-LinkE y primer blink', '2026-09-25', '2026-09-26', 'listo',
     'docs/instalacion/'),
    ('Entorno', 'Documentación paralela Linux y Windows', '2026-09-26', '2026-09-27', 'listo',
     'Windows sin verificar (⚠️)'),
    ('Entorno', 'firmware/manual y firmware/claude, monitor serie, flash desde MRS2', '2026-09-27', '2026-09-27',
     'listo', 'firmware/'),
    ('Relojes (CLK)', 'HSI vs HSE y proyecto RelojHSI', '2026-10-02', '2026-10-02', 'listo',
     'docs/conceptos/relojes-hsi-hse.md'),
    ('Relojes (CLK)', 'Pasos 0 a 6: registros, RTC, TIM1, HSITRIM, UART, enganche', '2026-10-03', '2026-10-04',
     'listo', 'firmware/manual/CLK_projects/'),
    ('Relojes (CLK)', 'Repaso guiado de las versiones', '2026-10-05', '2026-10-06', 'parcial',
     'faltan v4 a v6 y preguntas del v1c al v3'),
    ('Material de apoyo', 'Esquema lógico, recopilatorio y glosario (PDF)', '2026-10-04', '2026-10-05', 'listo',
     'docs/esquema_logico/, firmware/manual/NEU_projects/'),
    ('Neuronas (NEU)', 'Guía de estudio: 6 etapas, simulación LIF', '2026-10-04', '2026-10-04', 'listo',
     'firmware/manual/NEU_projects/GUIA.md'),
    ('Neuronas (NEU)', 'Etapa 1: spike PA5 → PA6 con EXTI; dos placas conectadas', '2026-10-06', '2026-10-06',
     'parcial', '1a ✅; faltan 1b y 1c'),
    ('Neuronas (NEU)', 'Conexión entre placas en los dos sentidos: resistores de 1,2 kΩ y GND común',
     '2026-12-03', '2026-12-03', 'listo', 'docs/hardware.md, docs/pendiente_avance_2026-12-03.md'),
    ('Neuronas (NEU)', 'Etapas 2 a 6: TIM3, neurona LIF, sinapsis entre placas', None, None, 'pendiente',
     'firmware/manual/NEU_projects/GUIA.md'),
    ('Documentación', 'Revisión: solo "Linux"; registro de horas', '2026-12-02', '2026-12-02', 'listo',
     'docs/registro_horas.md'),
]
ESTADO = {'listo': '✅ listo', 'parcial': '⏳ parcial', 'pendiente': '⬜ pendiente'}


def local(ts):
    return dt.datetime.fromisoformat(ts.replace('Z', '+00:00')).astimezone()


def jornada(t):
    return (t - dt.timedelta(hours=JORNADA_H)).date()


def eventos_activitywatch():
    """Eventos de ventana con el PC en uso, o [] si ActivityWatch no responde."""
    try:
        buckets = json.load(urllib.request.urlopen(AW + '/buckets/', timeout=10))
    except OSError:
        print('ActivityWatch no responde: solo se usan commits y evidencia manual.', file=sys.stderr)
        return []
    afk = next(b for b in buckets if b.startswith('aw-watcher-afk'))
    win = next(b for b in buckets if b.startswith('aw-watcher-window'))
    query = [f'afk = flood(query_bucket("{afk}"));',
             'activo = filter_keyvals(afk, "status", ["not-afk"]);',
             f'win = flood(query_bucket("{win}"));',
             'RETURN = filter_period_intersect(win, activo);']
    body = json.dumps({'timeperiods': [f'{AW_INICIO}/{FIN}'], 'query': query}).encode()
    req = urllib.request.Request(AW + '/query/', data=body, headers={'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=600))[0]


def clasificar(app, titulo):
    texto = app + ' ' + titulo
    if app.startswith('MounRiver') or DESARROLLO.search(texto):
        return 'desarrollo'
    if INVESTIGACION.search(texto):
        return 'investigacion'
    return None


def commits():
    out = subprocess.run(['git', '-C', REPO, 'log', '--format=%aI|%s'], capture_output=True,
                         text=True, check=True).stdout
    return [(local(l.split('|', 1)[0]), l.split('|', 1)[1]) for l in out.splitlines() if l]


def calcular():
    tramos = []                                  # (inicio, fin) de toda la evidencia
    activo = collections.defaultdict(lambda: collections.Counter())
    for e in eventos_activitywatch():
        tipo = clasificar(e['data'].get('app', ''), e['data'].get('title', ''))
        if not tipo:
            continue
        ini = local(e['timestamp'])
        fin = ini + dt.timedelta(seconds=e['duration'])
        if e['duration'] >= MIN_EVENTO_S:
            tramos.append((ini, fin))
        activo[jornada(ini)][tipo] += e['duration'] / 3600
    lista_commits = commits()
    for (t, _s) in lista_commits:
        tramos.append((t - dt.timedelta(minutes=MARGEN_MIN), t))
    zona = dt.datetime.now().astimezone().tzinfo
    for (a, b, _nota) in EVIDENCIA_MANUAL:
        tramos.append((dt.datetime.strptime(a, '%Y-%m-%d %H:%M').replace(tzinfo=zona),
                       dt.datetime.strptime(b, '%Y-%m-%d %H:%M').replace(tzinfo=zona)))
    # bloques de trabajo: se unen los tramos separados por menos de PAUSA_MIN
    tramos.sort()
    bloques = []
    for (a, b) in tramos:
        if bloques and (a - bloques[-1][1]).total_seconds() <= PAUSA_MIN * 60:
            bloques[-1][1] = max(bloques[-1][1], b)
        else:
            bloques.append([a, b])
    # cada bloque cuenta en la jornada en que empieza (las noches largas, en un solo dia)
    sesion = collections.Counter()
    for (a, b) in bloques:
        sesion[jornada(a)] += (b - a).total_seconds() / 3600
    n_commits = collections.Counter(jornada(t) for (t, _s) in lista_commits)
    dias = sorted(set(sesion) | set(activo))
    filas = []
    for d in dias:
        des, inv = activo[d]['desarrollo'], activo[d]['investigacion']
        if sesion[d] < 0.1 and des + inv < 0.1:
            continue                              # minutos sueltos: no es una sesion
        inicio_aw = jornada(local(AW_INICIO))
        fuente = 'medido' if d > inicio_aw else ('mixto' if d == inicio_aw else 'estimado')
        filas.append({'dia': d.isoformat(), 'sesion_h': round(sesion[d], 2),
                      'desarrollo_h': round(des, 2), 'investigacion_h': round(inv, 2),
                      'commits': n_commits[d], 'fuente': fuente})
    return filas, bloques


def semanas(filas):
    por_semana = collections.OrderedDict()
    for f in filas:
        d = dt.date.fromisoformat(f['dia'])
        lunes = d - dt.timedelta(days=d.weekday())
        s = por_semana.setdefault(lunes, {'lunes': lunes.isoformat(), 'sesion_h': 0, 'activo_h': 0,
                                          'dias': 0, 'commits': 0, 'fuentes': set()})
        s['sesion_h'] += f['sesion_h']
        s['activo_h'] += f['desarrollo_h'] + f['investigacion_h']
        s['dias'] += 1
        s['commits'] += f['commits']
        s['fuentes'].add(f['fuente'])
    for s in por_semana.values():
        s['sesion_h'] = round(s['sesion_h'], 1)
        s['activo_h'] = round(s['activo_h'], 1)
        s['fuentes'] = sorted(s['fuentes'])
    return list(por_semana.values())


MESES = 'ene feb mar abr may jun jul ago sep oct nov dic'.split()


def fecha_corta(d):
    return f'{d.day} {MESES[d.month - 1]}'


def horas(h):
    return f'{int(h)} h {round((h - int(h)) * 60):02d} min' if h else '—'


def tablas_md(filas, sem):
    lineas = ['### Horas por semana', '',
              '| Semana | Días con trabajo | Commits | Sesión | Activo frente al PC | Fuente |',
              '|---|---:|---:|---:|---:|---|']
    anterior = None
    for s in sem:
        lunes = dt.date.fromisoformat(s['lunes'])
        domingo = lunes + dt.timedelta(days=6)
        if anterior and (lunes - anterior).days > 7:
            desde, hasta = anterior + dt.timedelta(days=7), lunes - dt.timedelta(days=1)
            n = (lunes - desde).days // 7
            lineas.append(f'| {fecha_corta(desde)} – {fecha_corta(hasta)} | 0 | 0 | — | — | '
                          f'sin trabajo registrado ({n} semana{"s" if n > 1 else ""}) |')
        anterior = lunes
        activo = horas(s['activo_h']) if s['fuentes'] != ['estimado'] else 'sin datos'
        lineas.append(f"| {fecha_corta(lunes)} – {fecha_corta(domingo)} | {s['dias']} | {s['commits']} | "
                      f"{horas(s['sesion_h'])} | {activo} | {', '.join(s['fuentes'])} |")
    tot_s = sum(s['sesion_h'] for s in sem)
    tot_a = sum(s['activo_h'] for s in sem)
    lineas += [f"| **Total** | **{sum(s['dias'] for s in sem)}** | **{sum(s['commits'] for s in sem)}** | "
               f"**{horas(tot_s)}** | **{horas(tot_a)}** (desde el 3 oct) | |", '',
               '### Horas por día', '',
               '| Día | Commits | Sesión | Activo: desarrollo | Activo: investigación | Fuente |',
               '|---|---:|---:|---:|---:|---|']
    for f in filas:
        d = dt.date.fromisoformat(f['dia'])
        sin = f['fuente'] == 'estimado'
        lineas.append(f"| {d.isoformat()} ({'lun mar mié jue vie sáb dom'.split()[d.weekday()]}) | {f['commits']} | "
                      f"{horas(f['sesion_h'])} | {'—' if sin else horas(f['desarrollo_h'])} | "
                      f"{'—' if sin else horas(f['investigacion_h'])} | {f['fuente']} |")
    return '\n'.join(lineas)


def gantt_md():
    lineas = ['```mermaid', 'gantt', '    title Avance por parte', '    dateFormat YYYY-MM-DD',
              '    axisFormat %d %b']
    seccion = None
    for i, (sec, parte, ini, fin, estado, _nota) in enumerate(PARTES):
        if not ini:
            continue
        if sec != seccion:
            lineas.append(f'    section {sec}')
            seccion = sec
        dias = (dt.date.fromisoformat(fin) - dt.date.fromisoformat(ini)).days + 1
        etiqueta = 'done' if estado == 'listo' else 'active'
        nombre = parte.replace(':', ' ·').replace(';', ',').replace('"', '')   # Mermaid corta en : y ;
        lineas.append(f'    {nombre} :{etiqueta}, p{i}, {ini}, {dias}d')
    lineas.append('```')
    tabla = ['', '| Sección | Parte | Fechas | Estado | Qué falta o dónde está |', '|---|---|---|---|---|']
    for (sec, parte, ini, fin, estado, nota) in PARTES:
        fechas = '—' if not ini else (fecha_corta(dt.date.fromisoformat(ini)) if ini == fin else
                                      f'{fecha_corta(dt.date.fromisoformat(ini))} – {fecha_corta(dt.date.fromisoformat(fin))}')
        tabla.append(f'| {sec} | {parte} | {fechas} | {ESTADO[estado]} | {nota} |')
    return '\n'.join(lineas + tabla)


def main():
    filas, _bloques = calcular()
    sem = semanas(filas)
    if '--json' in sys.argv:
        json.dump({'dias': filas, 'semanas': sem, 'partes': PARTES,
                   'generado': dt.datetime.now().astimezone().isoformat(timespec='minutes')},
                  sys.stdout, ensure_ascii=False, indent=1)
        return
    texto = open(MD, encoding='utf-8').read()
    for (marca, contenido) in [('horas', tablas_md(filas, sem)), ('gantt', gantt_md())]:
        texto = re.sub(rf'(<!-- {marca}:inicio -->\n).*?(<!-- {marca}:fin -->)',
                       lambda m: m.group(1) + contenido + '\n' + m.group(2), texto, flags=re.S)
    open(MD, 'w', encoding='utf-8').write(texto)
    print('actualizado:', os.path.relpath(MD, REPO))


if __name__ == '__main__':
    main()
