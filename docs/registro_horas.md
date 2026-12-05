# Registro de horas y avance

Cuánto tiempo llevó cada semana del proyecto y qué se avanzó en cada parte. El detalle técnico de cada sesión está en la [bitácora](bitacora.md).

## Cómo se mide

Las tablas de abajo las genera [`registro_horas.py`](registro_horas.py) (Python 3, sin bibliotecas extra), con tres fuentes:

1. **ActivityWatch**, un registro local de la ventana activa y de si el PC está en uso. Funciona desde el **3 de octubre** a las 18:21. Cuenta como trabajo del proyecto las ventanas cuyo título lo nombra: MounRiver Studio, los PDF del CH32, el repo en GitHub, las conversaciones de Claude Code sobre el proyecto y los papers de computación neuromórfica.
2. **Los commits del repo.** Cada uno cuenta como 30 minutos de trabajo previo.
3. **Anotaciones de la bitácora:** dos para los días anteriores a ActivityWatch (el intento de instalación de las 23:17 del 25-sep y las capturas de MRS2 del 3-oct) y dos para el trabajo por voz con las placas del 3-dic, que ActivityWatch no registra como proyecto.

Cada día da dos cifras:

- **Sesión:** la duración de los bloques de trabajo. Se unen todas las fuentes, y un bloque se corta si pasan más de 30 minutos sin actividad del proyecto. Es la cifra para comparar semanas.
- **Activo frente al PC:** solo el tiempo medido por ActivityWatch con una ventana del proyecto en foco. Es un mínimo, porque no cuenta el trabajo con las manos en la placa ni las esperas mientras Claude Code trabaja.

Cada jornada va de 06:00 a 06:00, así el trabajo de madrugada cuenta en el día en que empezó. Los días marcados **estimado** (antes del 3-oct) solo tienen commits y anotaciones, y probablemente se quedan cortos.

**Para seguir registrando:** dejar ActivityWatch encendido y, al terminar cada semana, correr

```bash
python3 docs/registro_horas.py
```

El script reescribe las tablas y la carta Gantt de este archivo. Las partes del proyecto (sus fechas y su estado) se editan a mano en la lista `PARTES` del script.

## Horas

<!-- horas:inicio -->
### Horas por semana

| Semana | Días con trabajo | Commits | Sesión | Activo frente al PC | Fuente |
|---|---:|---:|---:|---:|---|
| 21 sep – 27 sep | 2 | 18 | 6 h 12 min | sin datos | estimado |
| 28 sep – 4 oct | 3 | 27 | 11 h 54 min | 5 h 00 min | estimado, medido, mixto |
| 5 oct – 11 oct | 2 | 6 | 9 h 30 min | 6 h 00 min | medido |
| 12 oct – 18 oct | 0 | 0 | — | — | sin trabajo registrado (1 semana) |
| 19 oct – 25 oct | 1 | 0 | 0 h 18 min | 0 h 06 min | medido |
| 26 oct – 29 nov | 0 | 0 | — | — | sin trabajo registrado (5 semanas) |
| 30 nov – 6 dic | 2 | 3 | 2 h 30 min | 0 h 48 min | medido |
| **Total** | **10** | **54** | **30 h 24 min** | **11 h 54 min** (desde el 3 oct) | |

### Horas por día

| Día | Commits | Sesión | Activo: desarrollo | Activo: investigación | Fuente |
|---|---:|---:|---:|---:|---|
| 2026-09-25 (vie) | 11 | 3 h 10 min | — | — | estimado |
| 2026-09-27 (dom) | 7 | 3 h 01 min | — | — | estimado |
| 2026-10-02 (vie) | 2 | 1 h 00 min | — | — | estimado |
| 2026-10-03 (sáb) | 24 | 7 h 49 min | 3 h 04 min | — | mixto |
| 2026-10-04 (dom) | 1 | 3 h 05 min | 0 h 53 min | 1 h 01 min | medido |
| 2026-10-05 (lun) | 2 | 5 h 06 min | 3 h 50 min | 0 h 01 min | medido |
| 2026-10-06 (mar) | 4 | 4 h 25 min | 2 h 10 min | 0 h 02 min | medido |
| 2026-10-21 (mié) | 0 | 0 h 20 min | 0 h 07 min | — | medido |
| 2026-12-02 (mié) | 2 | 1 h 07 min | 0 h 36 min | — | medido |
| 2026-12-03 (jue) | 1 | 1 h 21 min | 0 h 02 min | 0 h 08 min | medido |
<!-- horas:fin -->

## Avance por parte

<!-- gantt:inicio -->
```mermaid
gantt
    title Avance por parte
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    section Entorno
    MRS2, toolchain, WCH-LinkE y primer blink :done, p0, 2026-09-25, 2d
    Documentación paralela Linux y Windows :done, p1, 2026-09-26, 2d
    firmware/manual y firmware/claude, monitor serie, flash desde MRS2 :done, p2, 2026-09-27, 1d
    section Relojes (CLK)
    HSI vs HSE y proyecto RelojHSI :done, p3, 2026-10-02, 1d
    Pasos 0 a 6 · registros, RTC, TIM1, HSITRIM, UART, enganche :done, p4, 2026-10-03, 2d
    Repaso guiado de las versiones :active, p5, 2026-10-05, 2d
    section Material de apoyo
    Esquema lógico, recopilatorio y glosario (PDF) :done, p6, 2026-10-04, 2d
    section Neuronas (NEU)
    Guía de estudio · 6 etapas, simulación LIF :done, p7, 2026-10-04, 1d
    Etapa 1 · spike PA5 → PA6 con EXTI, dos placas conectadas :active, p8, 2026-10-06, 1d
    Conexión entre placas en los dos sentidos · resistores de 1,2 kΩ y GND común :done, p9, 2026-12-03, 1d
    section Documentación
    Revisión · solo Linux, registro de horas :done, p11, 2026-12-02, 1d
```

| Sección | Parte | Fechas | Estado | Qué falta o dónde está |
|---|---|---|---|---|
| Entorno | MRS2, toolchain, WCH-LinkE y primer blink | 25 sep – 26 sep | ✅ listo | docs/instalacion/ |
| Entorno | Documentación paralela Linux y Windows | 26 sep – 27 sep | ✅ listo | Windows sin verificar (⚠️) |
| Entorno | firmware/manual y firmware/claude, monitor serie, flash desde MRS2 | 27 sep | ✅ listo | firmware/ |
| Relojes (CLK) | HSI vs HSE y proyecto RelojHSI | 2 oct | ✅ listo | docs/conceptos/relojes-hsi-hse.md |
| Relojes (CLK) | Pasos 0 a 6: registros, RTC, TIM1, HSITRIM, UART, enganche | 3 oct – 4 oct | ✅ listo | firmware/manual/CLK_projects/ |
| Relojes (CLK) | Repaso guiado de las versiones | 5 oct – 6 oct | ⏳ parcial | faltan v4 a v6 y preguntas del v1c al v3 |
| Material de apoyo | Esquema lógico, recopilatorio y glosario (PDF) | 4 oct – 5 oct | ✅ listo | docs/esquema_logico/, firmware/manual/NEU_projects/ |
| Neuronas (NEU) | Guía de estudio: 6 etapas, simulación LIF | 4 oct | ✅ listo | firmware/manual/NEU_projects/GUIA.md |
| Neuronas (NEU) | Etapa 1: spike PA5 → PA6 con EXTI; dos placas conectadas | 6 oct | ⏳ parcial | 1a ✅; faltan 1b y 1c |
| Neuronas (NEU) | Conexión entre placas en los dos sentidos: resistores de 1,2 kΩ y GND común | 3 dic | ✅ listo | docs/hardware.md, docs/pendiente_avance_2026-12-03.md |
| Neuronas (NEU) | Etapas 2 a 6: TIM3, neurona LIF, sinapsis entre placas | — | ⬜ pendiente | firmware/manual/NEU_projects/GUIA.md |
| Documentación | Revisión: solo "Linux"; registro de horas | 2 dic | ✅ listo | docs/registro_horas.md |
<!-- gantt:fin -->
