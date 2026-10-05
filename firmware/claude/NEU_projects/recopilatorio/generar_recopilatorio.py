#!/usr/bin/env python3
"""Arma el recopilatorio para imprimir de los relojes del CH32V203K8T6.

Junta 28 páginas de los PDF oficiales de WCH y del esquema lógico del proyecto,
más 2 páginas propias (portada con índice y resumen), en
firmware/manual/NEU_projects/Recopilatorio_relojes_CH32V203K8T6.pdf.

A cada página copiada le agrega arriba una franja con su número, la fuente
exacta y qué mirar, y resalta lo importante: amarillo = lo que usa tu chip,
rojo = lo que no existe en el K8T6. Los resaltados se ubican buscando el texto
en la página (pdftotext -bbox), no con coordenadas fijas.

Requisitos: pypdf y reportlab (en ~/.venvs/esquema), pdftotext (poppler),
Chromium, y las fuentes locales que lista FUENTES (no están en git).
Uso, desde la raíz del repo:
    ~/.venvs/esquema/bin/python firmware/claude/NEU_projects/recopilatorio/generar_recopilatorio.py
"""
import html
import io
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter, Transformation
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

REPO = Path(__file__).resolve().parents[4]
SALIDA = REPO / 'firmware/manual/NEU_projects/Recopilatorio_relojes_CH32V203K8T6.pdf'
FECHA = '2026-10-05'

FUENTES = {
    'SCH': (Path.home() / 'Downloads/CH32V20xEVT/EVT/PUB/CH32V20xSCH.pdf',
            'Esquemáticos de las placas EVT (CH32V20xSCH.pdf) [L17]'),
    'EVB': (REPO / 'docs/CH32V20x-Evaluation-Board-Reference-EN.pdf',
            'Evaluation Board Reference V1.3 [R1]'),
    'DS': (REPO / 'docs/CH32V203DS0-V2.8-EN.pdf', 'Datasheet CH32V203 V2.8 [R15]'),
    'RM': (REPO / 'docs/CH32FV2x_V3xRM-V2.5-EN.pdf', 'Manual de referencia V2.5 [R14]'),
    'EL': (REPO / 'docs/esquema_logico/CH32V203K8T6_esquema_logico.pdf',
           'Esquema lógico del proyecto (docs/esquema_logico)'),
}

# Nombre corto de cada fuente, para el índice
CORTAS = {'SCH': 'Esquemáticos EVT', 'EVB': 'Board Reference', 'DS': 'Datasheet',
          'RM': 'Manual de referencia', 'EL': 'Esquema lógico'}

PARTES = {
    'A': 'La placa',
    'B': 'El chip por fuera',
    'C': 'Los relojes por dentro',
    'D': 'Los registros',
}

# Resaltados: (tipo, búsqueda, clase, etiqueta)
#   'linea': la línea de texto que contiene esa frase.
#   'fila':  la fila de una tabla de registro cuya columna Name tiene esa palabra.
#   'palabra': una palabra (o una secuencia de palabras), donde esté.
#   'rect':  un rectángulo fijo (x0, y0, x1, y1), con y medida desde arriba.
# clase 'si' = amarillo, lo que usa tu chip; 'no' = rojo, no existe en el K8T6.
PAGINAS = [
    # --- A. La placa ---
    dict(corto='Esquemático de la placa CH32V203K-R0', parte='A', fuente='SCH', pag=14,
         titulo='Esquemático oficial de tu placa, la CH32V203K-R0 (EVT de WCH)',
         nota='Busca el bloque XTAL: el cristal Y1 de 8 MHz, con C7 y C8 de 22 pF a GND, va a PD0/PD1 = '
              'OSC_IN/OSC_OUT del chip. No hay cristal de 32,768 kHz: la placa no tiene LSE. '
              'POWER: 5 V → U1 (regulador de 3,3 V). RST: S1 y C11.',
         marcas=[('rect', (378, 190, 525, 296), 'si', 'HSE: Y1 = 8 MHz, C7 = C8 = 22 pF'),
                 ('rect', (106, 324, 186, 344), 'si', 'OSC_IN / OSC_OUT')]),
    dict(corto='Foto y partes de la placa', parte='A', fuente='EVB', pag=6,
         titulo='La placa por fuera: las partes numeradas de la CH32V203K-R0',
         nota='Relaciona cada número de la foto con un bloque del esquemático de la página anterior '
              '(POWER, LED, USB, MCU, RST, PIN). Los LED solo se encienden si les pones un jumper a un GPIO.',
         marcas=[('linea', 'The CH32V203K-R0 EVT board', 'si', None)]),
    # --- B. El chip por fuera ---
    dict(corto='Distribución de pines (LQFP32)', parte='B', fuente='DS', pag=21,
         titulo='Distribución de pines: tu chip es el CH32V203K8T6 (LQFP32, abajo a la derecha)',
         nota='Ubica OSC_IN (pin 2), OSC_OUT (pin 3) y NRST (pin 4). En el LQFP32 no hay pines '
              'OSC32_IN/OSC32_OUT ni VBAT: por eso no hay LSE.',
         marcas=[('palabra', 'CH32V203K8T6', 'si', 'tu chip')]),
    dict(corto='Tabla de pines: OSC_IN, OSC_OUT y lo que falta', parte='B', fuente='DS', pag=23,
         titulo='Tabla de pines: columna LQFP32',
         nota='OSC_IN y OSC_OUT son los pines 2 y 3, y se pueden remapear como PD0/PD1 si no hay cristal. '
              'Un "-" en la columna LQFP32 significa que ese pin no existe en tu chip: VBAT, PC13, '
              'PC14/OSC32_IN y PC15/OSC32_OUT.',
         marcas=[('linea', 'OSC_IN', 'si', 'pin 2'),
                 ('linea', 'OSC_OUT', 'si', 'pin 3'),
                 ('rect', (52, 262, 300, 388), 'no', '"-" en LQFP32: no existen, sin VBAT ni LSE')]),
    dict(corto='Diagrama de bloques del chip', parte='B', fuente='DS', pag=9,
         titulo='Diagrama de bloques del chip: dónde están el RCC y los osciladores',
         nota='El RCC reparte el reloj a los buses HB, PB1 y PB2. Busca el HSE en OSC_IN/OSC_OUT; '
              'el LSE (OSC32) aparece porque la figura es de toda la familia, pero en el K8T6 no existe.',
         marcas=[('palabra', 'RCC', 'si', None), ('palabra', 'PLL', 'si', None),
                 ('rect', (410, 399, 492, 420), 'si', 'HSE'),
                 ('rect', (410, 440, 498, 460), 'no', 'LSE: no en K8T6')]),
    # --- C. Los relojes por dentro ---
    dict(corto='Fig. 3-3: árbol de relojes', parte='C', fuente='RM', pag=33,
         titulo='Fig. 3-3: árbol de relojes del CH32F203/V203/V303 (vale para tu chip)',
         nota='Es el mapa principal. Las cuatro fuentes a la izquierda: LSI, LSE (no existe en tu chip), '
              'HSE y HSI. Sigue el camino de tu configuración: HSI → PLL ×12 → SW → SYSCLK 96 MHz → HPRE → '
              'PPRE1/PPRE2. Nota al pie: al despertar de Stop/Standby el sistema vuelve al HSI.',
         marcas=[('rect', (144, 96, 168, 117), 'si', 'LSI'),
                 ('rect', (88, 133, 175, 156), 'no', 'LSE: no existe en el K8T6'),
                 ('rect', (94, 200, 170, 222), 'si', 'HSE (Y1)'),
                 ('rect', (187, 233, 212, 254), 'si', 'HSI')]),
    dict(corto='§3.3.2: HSI y HSE', parte='C', fuente='RM', pag=36,
         titulo='§3.3.2: HSI y HSE',
         nota='El §3.3.2 empieza al pie de la pág. 35 (no incluida): «HSI is a high-speed clock signal generated '
              'by an 8MHz RC oscillator…». Aquí: calibración (HSICAL/HSITRIM) y los dos modos del HSE. '
              'Tu placa usa el cristal (Fig. 3-6), no el bypass (Fig. 3-7).',
         marcas=[('linea', 'Figure 3-6', 'si', '= tu placa: Y1 + C7/C8'),
                 ('linea', 'Figure 3-7', 'no', 'bypass: no se usa'),
                 ('linea', 'Factory calibration', 'si', None)]),
    dict(corto='§3.3.3–3.3.4: LSI, LSE y PLL', parte='C', fuente='RM', pag=37,
         titulo='§3.3.3 LSI/LSE y §3.3.4 PLL',
         nota='El LSI (~40 kHz) alimenta al IWDG y puede alimentar al RTC. El LSE necesita un cristal de 32,768 kHz '
              'en OSC32_IN/OSC32_OUT, que tu chip no tiene. El PLL multiplica; se configura con el PLL apagado.',
         marcas=[('linea', '3.3.3 Low-speed', 'si', None),
                 ('linea', 'Figure 3-8', 'no', 'LSE: no aplica al K8T6'),
                 ('linea', 'Figure 3-9', 'no', None),
                 ('linea', '3.3.4 PLL', 'si', None)]),
    dict(corto='§3.3.5: SYSCLK, buses y RTC', parte='C', fuente='RM', pag=38,
         titulo='§3.3.5: SYSCLK, los buses (HCLK, PCLK1, PCLK2) y el reloj del RTC',
         nota='SYSCLK sale de HSI, HSE o PLL (campo SW). Después vienen los divisores de los buses. '
              'El RTC puede usar LSE, LSI o HSE dividido (en tu chip, HSE/512 = 15 625 Hz).',
         marcas=[('linea', '3.3.5.1', 'si', None), ('linea', '3.3.5.2', 'si', None),
                 ('linea', '3.3.5.3', 'si', None)]),
    dict(corto='§3.3.5.4–3.3.6: IWDG, MCO y CSS', parte='C', fuente='RM', pag=39,
         titulo='§3.3.5.4–3.3.6: IWDG, salida MCO y CSS',
         nota='El IWDG siempre usa el LSI. La MCO saca un reloj por PA8 (en el CLK paso 6 sacaste el HSI). '
              'El CSS vigila el HSE: si el cristal falla, pasa al HSI.',
         marcas=[('linea', '3.3.5.4', 'si', None), ('linea', '3.3.5.5', 'si', None),
                 ('linea', '3.3.6', 'si', None)]),
    dict(corto='HSE con cristal (Tabla 4-11, Fig. 4-5)', parte='C', fuente='DS', pag=46,
         titulo='Datasheet: el HSE con cristal (Tabla 4-11 y Fig. 4-5)',
         nota='La Fig. 4-5 es el circuito de tu placa: el cristal entre OSC_IN y OSC_OUT, con un condensador a GND '
              'en cada pata (en el esquemático, C7 y C8 de 22 pF). Lo del LSE (Fig. 4-4 y Tabla 4-12) no aplica.',
         marcas=[('linea', 'Figure 4-4', 'no', 'LSE: no aplica'),
                 ('linea', 'Table 4-11', 'si', None),
                 ('linea', 'Figure 4-5', 'si', '= Y1 + C7/C8 de tu placa'),
                 ('linea', 'Table 4-12', 'no', 'LSE: no aplica')]),
    dict(corto='Precisión del HSI y del LSI', parte='C', fuente='DS', pag=47,
         titulo='Datasheet: el HSI y el LSI (Tablas 4-13 y 4-14)',
         nota='El HSI tiene una precisión de −1,0/+1,6 % entre 0 y 70 °C; el tuyo midió −0,48 % (CLK, pasos 2 y 3). '
              'El LSI va de 25 a 60 kHz. La Fig. 4-6 (cristal de 32,768 kHz) no aplica.',
         marcas=[('linea', 'Figure 4-6', 'no', 'LSE: no aplica'),
                 ('linea', 'Table 4-13', 'si', None),
                 ('linea', 'Table 4-14', 'si', None)]),
    dict(corto='Lámina 3: fuentes, PLL y selector', parte='C', fuente='EL', pag=4,
         titulo='Lámina 3 del proyecto: fuentes, PLL y selector (el árbol de la pág. 8, solo con lo del K8T6)',
         nota='Así quedó dibujado el árbol de la Fig. 3-3. En gris, lo que no existe en el K8T6 o no se usa. '
              'Cada selector lleva el campo que lo controla, y cada fuente, sus bits ON/RDY.',
         marcas=[]),
    dict(corto='Lámina 4: distribución', parte='C', fuente='EL', pag=5,
         titulo='Lámina 4 del proyecto: distribución del reloj a los periféricos',
         nota='Desde SYSCLK: HPRE → HCLK, PPRE1 → PCLK1 (×2 hacia TIM2/TIM3 si el divisor no es 1), '
              'PPRE2 → PCLK2. Cada periférico tiene su habilitación de reloj (xxxEN).',
         marcas=[]),
    dict(corto='Lámina 7: respaldo y RTC', parte='C', fuente='EL', pag=8,
         titulo='Lámina 7 del proyecto: dominio de respaldo y RTC (LSI, LSE y HSE/512)',
         nota='El selector RTCSEL elige el reloj del RTC. Para cambiarlo hace falta un BDRST (CLK, paso 6).',
         marcas=[]),
    dict(corto='Lámina 6: secuencia de arranque', parte='C', fuente='EL', pag=7,
         titulo='Lámina 6 del proyecto: la secuencia de arranque como formas de onda (traza del CLK v1c)',
         nota='El orden en que SetSysClockTo96_HSI() mueve los bits: HSIPRE, divisores, PLL, PLLON → PLLRDY, '
              'SW → SWS. Es el "protocolo" de cada bloque: encender, esperar RDY y recién ahí usarlo.',
         marcas=[]),
    # --- D. Los registros ---
    dict(corto='Lámina 5: registros bit a bit', parte='D', fuente='EL', pag=6,
         titulo='Lámina 5 del proyecto: RCC_CTLR, RCC_CFGR0 y RCC_BDCTLR, bit a bit',
         nota='El resumen de las páginas que siguen: dónde está cada campo dentro de su registro de 32 bits, '
              'con los valores que mediste (CLK, pasos 1a y 1b).',
         marcas=[]),
    dict(corto='RCC_CTLR (1/2): PLL, HSICAL, HSITRIM', parte='D', fuente='RM', pag=41,
         titulo='RCC_CTLR (1/2): encendido y "listo" del HSI, el HSE y el PLL',
         nota='En tu configuración HSI: RCC_CTLR = 0x03006E83. HSICAL = 110 (0x6E) y HSITRIM = 16 están en el '
              'byte de abajo. PLLRDY y PLLON son los bits 25 y 24.',
         marcas=[('palabra', 'HSICAL[7:0]', 'si', None), ('palabra', 'HSITRIM[4:0]', 'si', None),
                 ('fila', 'PLLRDY', 'si', None), ('fila', 'PLLON', 'si', None)]),
    dict(corto='RCC_CTLR (2/2): HSE y HSI', parte='D', fuente='RM', pag=42,
         titulo='RCC_CTLR (2/2): HSE, HSICAL, HSITRIM y HSI',
         nota='Cada oscilador tiene su par ON (lo escribe el software) / RDY (lo escribe el hardware). '
              'HSITRIM suma pasos de ~17,8 kHz al HSICAL de fábrica (CLK, paso 4).',
         marcas=[('fila', 'HSERDY', 'si', None), ('fila', 'HSEON', 'si', None),
                 ('fila', 'HSICAL[7:0]', 'si', None), ('fila', 'HSITRIM[4:0]', 'si', None),
                 ('fila', 'HSIRDY', 'si', None), ('fila', 'HSION', 'si', None)]),
    dict(corto='RCC_CFGR0 (1/4): MCO', parte='D', fuente='RM', pag=43,
         titulo='RCC_CFGR0 (1/4): el mapa de bits y la salida MCO',
         nota='En tu configuración HSI: RCC_CFGR0 = 0x0028040A. MCO[3:0] elige qué reloj sale por PA8.',
         marcas=[('fila', 'MCO[3:0]', 'si', None)]),
    dict(corto='RCC_CFGR0 (2/4): PLLMUL', parte='D', fuente='RM', pag=44,
         titulo='RCC_CFGR0 (2/4): el multiplicador del PLL',
         nota='PLLMUL = 1010 → ×12 en tu chip. PLLXTPRE divide el HSE por 2 antes del PLL (con el HSE como fuente).',
         marcas=[('fila', 'PLLMUL[3:0]', 'si', None), ('fila', 'PLLXTPRE', 'si', None)]),
    dict(corto='RCC_CFGR0 (3/4): PLLSRC, PPRE1, PPRE2', parte='D', fuente='RM', pag=45,
         titulo='RCC_CFGR0 (3/4): fuente del PLL y divisores de PB1/PB2',
         nota='PLLSRC = 0 → el PLL toma el HSI (con HSIPRE = 1, sin dividir: págs. 29 y 30). '
              'PPRE1 = ÷2 → PCLK1 = 48 MHz. PPRE2 = ÷1 → PCLK2 = 96 MHz.',
         marcas=[('fila', 'PLLSRC', 'si', None), ('fila', 'PPRE2[2:0]', 'si', None),
                 ('fila', 'PPRE1[2:0]', 'si', None)]),
    dict(corto='RCC_CFGR0 (4/4): HPRE, SW, SWS', parte='D', fuente='RM', pag=46,
         titulo='RCC_CFGR0 (4/4): HPRE y el selector del reloj del sistema (SW/SWS)',
         nota='SW lo escribe el software ("quiero el PLL") y SWS lo confirma el hardware ("ya estoy en el PLL"). '
              'En tu configuración, SW = SWS = 10 (PLL). Debajo empieza RCC_INTR.',
         marcas=[('fila', 'HPRE[3:0]', 'si', None), ('fila', 'SWS[1:0]', 'si', None),
                 ('fila', 'SW[1:0]', 'si', None)]),
    dict(corto='RCC_BDCTLR (1/2): BDRST, RTCEN', parte='D', fuente='RM', pag=55,
         titulo='RCC_BDCTLR (1/2): dominio de respaldo y RTC',
         nota='BDRST reinicia el dominio de respaldo (hace falta para cambiar RTCSEL). RTCEN enciende el RTC.',
         marcas=[('fila', 'BDRST', 'si', None), ('fila', 'RTCEN', 'si', None)]),
    dict(corto='RCC_BDCTLR (2/2): RTCSEL y LSE', parte='D', fuente='RM', pag=56,
         titulo='RCC_BDCTLR (2/2): RTCSEL y el LSE (que tu chip no tiene)',
         nota='RTCSEL elige el reloj del RTC: 10 = LSI, 11 = HSE dividido (÷512 en tu chip). '
              'LSEON/LSERDY/LSEBYP existen en el registro, pero en el K8T6 no hay pines para el cristal.',
         marcas=[('fila', 'RTCSEL[1:0]', 'si', None),
                 ('fila', 'LSEBYP', 'no', 'LSE: no aplica'), ('fila', 'LSERDY', 'no', None),
                 ('fila', 'LSEON', 'no', None)]),
    dict(corto='RCC_RSTSCKR: LSION, LSIRDY', parte='D', fuente='RM', pag=57,
         titulo='RCC_RSTSCKR: encendido y "listo" del LSI',
         nota='LSION y LSIRDY son los bits 0 y 1, al final de la tabla. Arriba están las banderas de la causa del '
              'último reset.',
         marcas=[('fila', 'LSIRDY', 'si', None), ('fila', 'LSION', 'si', None)]),
    dict(corto='EXTEN_CTR (1/2)', parte='D', fuente='RM', pag=618,
         titulo='EXTEN_CTR (1/2): el HSIPRE y la entrada del PLL',
         nota='HSIPRE decide si el HSI entra al PLL dividido por 2 o entero. Con HSIPRE = 1 (tu caso), '
              '8 MHz × 12 = 96 MHz.',
         marcas=[('linea', 'HSIPRE', 'si', None)]),
    dict(corto='EXTEN_CTR (2/2): HSIPRE', parte='D', fuente='RM', pag=619,
         titulo='EXTEN_CTR (2/2): el bit HSIPRE',
         nota='Solo se puede escribir con el PLL apagado: por eso SetSysClockTo96_HSI() lo escribe antes de PLLON '
              '(lámina 6).',
         marcas=[('fila', 'HSIPRE', 'si', None)]),
]

AMARILLO = Color(1.0, 0.83, 0.0, alpha=0.32)
ROJO = Color(0.90, 0.22, 0.21, alpha=0.20)
ROJO_BORDE = HexColor('#c62828')
TINTA = HexColor('#1f2933')
GRIS = HexColor('#eef1f4')
GRIS_BORDE = HexColor('#9aa5b1')

BANDA = 58          # alto de la franja de arriba
MARGEN = 16         # margen de impresión arriba y abajo


def registrar_fuentes():
    base = Path('/usr/share/fonts/liberation')
    pdfmetrics.registerFont(TTFont('Sans', str(base / 'LiberationSans-Regular.ttf')))
    pdfmetrics.registerFont(TTFont('Sans-Bold', str(base / 'LiberationSans-Bold.ttf')))


def palabras(pdf, pagina):
    """Palabras de la página con su caja (x0, y0, x1, y1), y medida desde arriba."""
    salida = subprocess.run(['pdftotext', '-bbox', '-f', str(pagina), '-l', str(pagina), str(pdf), '-'],
                            capture_output=True, text=True, check=True).stdout
    return [(html.unescape(t), float(a), float(b), float(c), float(d)) for a, b, c, d, t in
            re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',
                       salida)]


def buscar(ws, tipo, busqueda, ancho):
    """Devuelve la caja (x0, y0, x1, y1) del resaltado, o lanza un error si no lo encuentra."""
    if tipo == 'rect':
        return busqueda
    if tipo == 'fila':
        candidatos = [w for w in ws if w[0] == busqueda and w[1] < 200]
        if not candidatos:
            raise LookupError(busqueda)
        _, _, y0, _, y1 = candidatos[0]
        return (70, y0, ancho - 70, y1)
    secuencia = busqueda.split()
    for i in range(len(ws) - len(secuencia) + 1):
        if all(ws[i + k][0].startswith(secuencia[k]) if k == len(secuencia) - 1 else ws[i + k][0] == secuencia[k]
               for k in range(len(secuencia))):
            x0, y0, x1, y1 = ws[i][1:]
            if tipo == 'palabra':
                return (x0, y0, ws[i + len(secuencia) - 1][3], y1)
            linea = [w for w in ws if abs(w[2] - y0) < 1.5]
            return (min(w[1] for w in linea), y0, max(w[3] for w in linea), y1)
    raise LookupError(busqueda)


def franja(c, ancho, alto, numero, total, p):
    """Dibuja la franja de arriba: número, título, qué mirar y la fuente."""
    x, y, w = 20, alto - MARGEN - BANDA, ancho - 40
    c.setFillColor(GRIS)
    c.setStrokeColor(GRIS_BORDE)
    c.roundRect(x, y, w, BANDA, 5, stroke=1, fill=1)
    c.setFillColor(TINTA)
    c.setFont('Sans-Bold', 16)
    c.drawCentredString(x + 19, y + BANDA - 24, f'{numero}')
    c.setFont('Sans', 7)
    c.drawCentredString(x + 19, y + BANDA - 34, f'de {total}')
    texto_x, texto_w = x + 40, w - 48
    c.setFont('Sans-Bold', 8.6)
    c.drawString(texto_x, y + BANDA - 12, f"{PARTES[p['parte']]} · {p['titulo']}")
    lineas = simpleSplit('Mira: ' + p['nota'], 'Sans', 7.6, texto_w)
    if len(lineas) > 3:
        raise ValueError(f'Nota demasiado larga en la página {numero}')
    c.setFont('Sans', 7.6)
    for k, linea in enumerate(lineas):
        c.drawString(texto_x, y + BANDA - 22.5 - 8.8 * k, linea)
    c.setFont('Sans', 6.6)
    c.setFillColor(HexColor('#52606d'))
    c.drawString(texto_x, y + 5, f"Fuente: {FUENTES[p['fuente']][1]}, pág. {p['pag']} del visor PDF")
    c.drawRightString(x + w - 8, y + 5, 'Recopilatorio de relojes · CH32V203K8T6')


def marcas(c, ws, p, escala, dx, dy, alto_fuente, ancho_fuente):
    for tipo, busqueda, clase, etiqueta in p['marcas']:
        x0, y0, x1, y1 = buscar(ws, tipo, busqueda, ancho_fuente)
        X0, X1 = dx + escala * (x0 - 2), dx + escala * (x1 + 2)
        Y0, Y1 = dy + escala * (alto_fuente - y1 - 1.5), dy + escala * (alto_fuente - y0 + 1.5)
        c.setFillColor(AMARILLO if clase == 'si' else ROJO)
        c.setStrokeColor(ROJO_BORDE)
        c.setLineWidth(0.7)
        c.rect(X0, Y0, X1 - X0, Y1 - Y0, stroke=1 if clase == 'no' else 0, fill=1)
        if etiqueta:
            c.setFont('Sans-Bold', 6.8)
            w = pdfmetrics.stringWidth(etiqueta, 'Sans-Bold', 6.8)
            ex, ey = min(X1 + 3, ancho_fuente * escala + dx - w - 4), Y0 + (Y1 - Y0) / 2 - 2.4
            if X1 + 3 + w > ancho_fuente * escala + dx:
                ex, ey = X0, Y1 + 2
            c.setFillColor(Color(1, 1, 1, alpha=0.85))
            c.rect(ex - 1.5, ey - 1.8, w + 3, 8.4, stroke=0, fill=1)
            c.setFillColor(ROJO_BORDE if clase == 'no' else HexColor('#7a5a00'))
            c.drawString(ex, ey, etiqueta)


def pagina_copiada(numero, total, p):
    origen = PdfReader(str(FUENTES[p['fuente']][0])).pages[p['pag'] - 1]
    ancho, alto = float(origen.mediabox.width), float(origen.mediabox.height)
    escala = (alto - BANDA - 2 * MARGEN - 6) / alto
    dx, dy = (ancho - escala * ancho) / 2, MARGEN
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=(ancho, alto))
    franja(c, ancho, alto, numero, total, p)
    marcas(c, palabras(FUENTES[p['fuente']][0], p['pag']), p, escala, dx, dy, alto, ancho)
    c.save()
    hoja = PdfWriter().add_blank_page(width=ancho, height=alto)
    hoja.merge_transformed_page(origen, Transformation().scale(escala).translate(dx, dy))
    hoja.merge_page(PdfReader(io.BytesIO(buffer.getvalue())).pages[0])
    return hoja


def paginas_propias(total):
    """Portada con índice y página de resumen, en HTML pasado a PDF con Chromium."""
    filas = '\n'.join(
        f"<tr><td class='n'>{i + 3}</td><td>{PARTES[p['parte']]}</td><td>{html.escape(p['corto'])}</td>"
        f"<td>{CORTAS[p['fuente']]}, pág. {p['pag']}</td></tr>"
        for i, p in enumerate(PAGINAS))
    plantilla = (Path(__file__).parent / 'paginas_propias.html').read_text(encoding='utf-8')
    contenido = plantilla.replace('{{FILAS}}', filas).replace('{{TOTAL}}', str(total)).replace('{{FECHA}}', FECHA)
    chromium = shutil.which('chromium') or shutil.which('chromium-browser') or os.environ.get('CHROME')
    with tempfile.TemporaryDirectory() as tmp:
        entrada, salida = Path(tmp) / 'propias.html', Path(tmp) / 'propias.pdf'
        entrada.write_text(contenido, encoding='utf-8')
        subprocess.run([chromium, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                        f'--print-to-pdf={salida}', entrada.as_uri()],
                       check=True, capture_output=True)
        return PdfReader(io.BytesIO(salida.read_bytes()))


def main():
    for clave, (ruta, _) in FUENTES.items():
        if not ruta.exists():
            raise SystemExit(f'Falta la fuente {clave}: {ruta}')
    registrar_fuentes()
    total = len(PAGINAS) + 2
    escritor = PdfWriter()
    propias = paginas_propias(total)
    if len(propias.pages) != 2:
        raise SystemExit(f'Las páginas propias deberían ser 2 y son {len(propias.pages)}')
    for pagina in propias.pages:
        escritor.add_page(pagina)
    for i, p in enumerate(PAGINAS):
        escritor.add_page(pagina_copiada(i + 3, total, p))
    escritor.add_metadata({'/Title': 'Los relojes del CH32V203K8T6: recopilatorio para imprimir',
                           '/Author': 'Proyecto computador neuromórfico (armado con Claude Code)',
                           '/Subject': 'HSI, HSE, LSI y LSE del CH32V203K8T6 y la placa CH32V203K-R0'})
    escritor.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with open(SALIDA, 'wb') as f:
        escritor.write(f)
    print(f'{SALIDA} ({total} páginas, {SALIDA.stat().st_size / 1e6:.1f} MB)')


if __name__ == '__main__':
    main()
