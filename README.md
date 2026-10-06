# Computador neuromórfico

Investigación paso a paso para construir un computador neuromórfico con microcontroladores **WCH CH32 (RISC-V)**, desarrollado con **MounRiver Studio II** y el programador **WCH-LinkE**.

Se documenta **en paralelo para 🐧 Omarchy/Arch Linux y 🪟 Windows**. El trabajo práctico se hace en Omarchy, y los pasos de Windows se marcan como ⚠️ sin verificar hasta probarlos.

Todo el proceso queda documentado en [docs/bitacora.md](docs/bitacora.md), desde la preparación del entorno. Lo revisado y aprendido en cada sesión de estudio queda en [docs/bitacoras_de_sesiones_/](docs/bitacoras_de_sesiones_/README.md). El **esquema lógico** del chip (relojes, registros y montaje de medición, con la fuente de cada bloque) está en [docs/esquema_logico/](docs/esquema_logico/README.md).

<table>
  <tr>
    <td><img src="docs/img/01-placa-ch32v203-blink.jpeg" alt="Placa CH32V203K8T6 EVT con el blink funcionando" width="100%"></td>
    <td><img src="docs/img/02-wch-linke-modo-riscv.jpeg" alt="WCH-LinkE en modo RISC-V" width="100%"></td>
    <td><img src="docs/img/03-placa-jumpers-led-p1.jpeg" alt="Jumpers LED1→PA0 y LED2→PA1 en el header P1" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><sub>CH32V203K8T6 EVT con el blink funcionando (LED2 encendido)</sub></td>
    <td align="center"><sub>WCH-LinkE en modo RISC-V (LED azul apagado)</sub></td>
    <td align="center"><sub>Jumpers LED1→PA0 y LED2→PA1 en el header P1</sub></td>
  </tr>
</table>

Más fotos en [documentation_photos/](documentation_photos/).

## Avance

| Etapa | Proyecto o documento | Estado | Resultado |
|---|---|---|---|
| Entorno: MRS2, toolchain y WCH-LinkE | [docs/instalacion/](docs/instalacion/README.md) | ✅ Linux · ⚠️ Windows | Compilar, flashear y leer la UART desde el IDE y desde la terminal |
| Prueba del entorno | `claude/Blink_CH32V203K8T`, `manual/Blink_CH32V203K8T` | ✅ | LED1/LED2 alternados, y `printf` por USART1 en el de Claude |
| Interrupciones externas | `manual/EXTI_CH32V203K8T` | ⏳ | Proyecto creado; todavía tiene el código de la plantilla. Sirve de calentamiento para la etapa 1 de NEU |
| Teoría de relojes HSI vs HSE | [docs/conceptos/relojes-hsi-hse.md](docs/conceptos/relojes-hsi-hse.md) | ✅ | Por qué el reloj interno encaja con un sistema neuromórfico (GALS, sin reloj global) |
| Medir el HSI contra el cristal | `claude/RelojHSI_CH32V203K8T` | ✅ 2026-10-02 | Con el trim de fábrica, el HSI va a −0,55 %. `HSITRIM` lo mueve de −4,05 % a +2,81 %. En el trim 18 se engancha en fase al cristal |
| Las perillas del reloj, escritas a mano | `manual/CLK_CH32V203K8T_v1a` (pasos 0 y 1a), `manual/CLK_CH32V203K8T_v1b` (paso 1b), `manual/CLK_CH32V203K8T_v1c` (paso 1c), `manual/CLK_projects/CLK_CH32V203K8T_v2` a `_v6` (pasos 2 a 6) | ✅ los 6 pasos, el 1c también con depurador | Registros del RCC leídos y entendidos bit por bit ([sesión del 2026-10-03](docs/bitacoras_de_sesiones_/README.md)). Pasar de HSE a HSI cambia solo 4 bits. Con el RTC como regla, el HSI mide −0,48 % (pasos 2 y 3; el control con el cristal da error 0). `HSITRIM` lo mueve de −4,01 % a +2,88 %, con pasos de ~17,8 kHz, y en el trim 18 se engancha al cristal (paso 4). La UART hacia el WCH-LinkE aguanta de −4,87 % a +6,16 % (paso 5). Con el cristal oscilando el HSI se acelera +194…+889 ppm, y el trim 18 está al borde del enganche; la salida MCO no influye (paso 6). Con el depurador, `PLLRDY` ya vale 1 justo después de `PLLON = 1`, porque el depurador detiene la CPU pero no los relojes (1c). Preguntas de cada paso en [CLK_projects/README.md](firmware/manual/CLK_projects/README.md) |
| Neuronas y *spikes* (NEU) | [Guía de estudio](firmware/manual/NEU_projects/GUIA.md) · `manual/NEU_projects/` · [simulación](firmware/claude/NEU_projects/sim_lif.py) · [recopilatorio de relojes para imprimir](firmware/manual/NEU_projects/Recopilatorio_relojes_CH32V203K8T6.pdf) · [glosario de siglas](firmware/manual/NEU_projects/Glosario_siglas_CH32V203K8T6.pdf) | ⬜ guía lista (2026-10-04) · etapa 1: `manual/NEU_projects/NEU_CH32V203K8T_v1` (código de Claude a pedido del usuario) flasheado en las dos placas; falta la prueba con el jumper PA5 → PA6 | Seis etapas: el *spike* por EXTI (PA5 → PA6), medir intervalos con la captura de TIM3, una neurona LIF, y con dos placas: E4a (el reloj de la otra placa), E4b (sinapsis A → B) y E4c (sincronización). Preguntas en [NEU_projects/README.md](firmware/manual/NEU_projects/README.md) |
| Dos nodos comunicados por *spikes* (E4) | Etapas 4 a 6 de la guía NEU · [las dos placas](docs/hardware.md) | ⬜ · las dos placas conectadas, cada una con su WCH-LinkE (2026-10-06) | Placa A: `HSICAL` = 110, HSI a −0,60 % contra su cristal. Placa B: `HSICAL` = 190, y con su cristal encendido el HSI da 8 MHz exactos (probablemente enganchado). Se flashea cada una con `make flash LINK=<serie>` |

## Estructura

```
computador_neuromorfico/
├── README.md
├── CLAUDE.md                  ← instrucciones para Claude Code (mantener bitácora)
├── docs/
│   ├── bitacora.md            ← registro cronológico de la investigación
│   ├── instalacion/
│   │   ├── README.md          ← tabla paso a paso Linux ↔ Windows
│   │   ├── linux-omarchy.md   ← guía Omarchy/Arch (verificada)
│   │   └── windows.md         ← guía Windows (⚠️ sin verificar)
│   ├── hardware.md            ← placa, programador, cableado, pinout
│   ├── conceptos/             ← explicaciones de fondo (p. ej. relojes HSI vs HSE)
│   ├── bitacoras_de_sesiones_/ ← lo revisado y aprendido en cada sesión de estudio
│   ├── esquema_logico/      ← esquema lógico del CH32V203K8T6: PDF, láminas SVG y su generador
│   ├── referencias.md         ← manuales, papers, links
│   └── img/                   ← imágenes usadas en este README
├── documentation_photos/      ← registro fotográfico del proceso
└── firmware/
    ├── manual/                ← proyectos que escribe el usuario desde cero, para aprender
    │   ├── Blink_CH32V203K8T/
    │   ├── EXTI_CH32V203K8T/
    │   ├── CLK_CH32V203K8T_v1a/ ← perillas del reloj paso a paso, con guía de estudio en su README (pasos 0 y 1a)
    │   ├── CLK_CH32V203K8T_v1b/ ← paso 1b: el mismo programa con el reloj del sistema desde el HSI
    │   ├── CLK_CH32V203K8T_v1c/ ← paso 1c: el 1b más una traza de SetSysClockTo96_HSI(), para revisar con el depurador
    │   ├── CLK_projects/        ← proyectos CLK desde el v2 (los v1 no se movieron: MRS2 guarda rutas absolutas); README = preguntas de cada paso
    │   │   ├── CLK_CH32V203K8T_v2/ ← paso 2: el RTC contando el cristal como regla para medir el HSI
    │   │   ├── CLK_CH32V203K8T_v3/ ← paso 3: ventanas de 500 ms hechas por TIM1 con interrupción
    │   │   ├── CLK_CH32V203K8T_v4/ ← paso 4: barrido de HSITRIM de 0 a 31
    │   │   ├── CLK_CH32V203K8T_v5/ ← paso 5: BRR desajustado para encontrar el límite de la UART
    │   │   └── CLK_CH32V203K8T_v6/ ← paso 6: HSE encendido/apagado con el LSI como regla (enganche)
    │   └── NEU_projects/        ← neuronas y spikes: GUIA.md = guía de estudio (6 etapas), README = preguntas, y dos PDF para imprimir: el recopilatorio de relojes y el glosario de siglas; las versiones NEU_CH32V203K8T_v1… se crean al avanzar
    └── claude/                ← proyectos armados por Claude Code
        ├── Blink_CH32V203K8T/ ← prueba del entorno (blink LED1/LED2)
        ├── RelojHSI_CH32V203K8T/ ← mide el HSI contra el cristal (E1–E3, enganche HSI↔HSE)
        ├── CLK_projects/        ← respaldo de los proyectos CLK (v1a a v6), nombre interno *_claude
        └── NEU_projects/        ← versiones de referencia de Claude de cada etapa (NEU_CH32V203K8T_v1…, nombre interno *_claude), sim_lif.py (simulación de la neurona LIF), y recopilatorio/ y glosario/ (generan los dos PDF)
```

Cada etapa del firmware va en su propia carpeta dentro de `firmware/manual/` o `firmware/claude/`, según quién la escribió.

**Proyectos versionados (así se trabaja desde el 2026-10-04).** Cada tema de estudio es una serie de versiones agrupadas en `firmware/<autor>/<Tema>_projects/`. Hay un proyecto MRS2 completo por paso del plan, con nombres como `CLK_CH32V203K8T_v1a`, `_v1b`, `_v1c` y `_v2`: el número es el paso y la letra, la parte dentro del paso. Las versiones cerradas no se modifican; para avanzar se crea la siguiente y se copia el código de la anterior. Claude mantiene un respaldo de cada versión en `firmware/claude/<Tema>_projects/`, con el nombre interno terminado en `_claude`. Las reglas completas están en [CLAUDE.md](CLAUDE.md). Los `v1` de CLK quedaron directamente en `firmware/manual/` porque se crearon antes de esta convención.

## Compilar, flashear y ver la salida

Cada proyecto se puede trabajar desde MounRiver Studio II o desde la terminal:

| | MounRiver Studio II | 🐧 Terminal Omarchy / Arch | 🪟 Terminal Windows (Git Bash) |
|---|---|---|---|
| Compilar | F7 | `make` | `make` ⚠️ |
| Flashear | F8 | `make flash` | `make flash` ⚠️ |
| Limpiar | — | `make clean` | `make clean` ⚠️ |
| Ver la salida serie (115200) | `Ctrl+Shift+P` → `open serial terminal` → puerto del WCH-LinkE | `picocom -b 115200 /dev/ttyACM0` | PuTTY en el `COMx` del Link ⚠️ |
| Requisitos | — | [linux-omarchy.md](docs/instalacion/linux-omarchy.md) | [windows.md](docs/instalacion/windows.md) |

- **Son dos sistemas de compilación independientes.** MRS2 compila con el `.cproject` y genera su propio `obj/makefile`, que no se edita ni va a git. Graba según el `.wvproj`. El `Makefile` de cada proyecto es solo para la terminal: el mismo archivo funciona en Linux y en Windows, y no afecta a F7/F8. En `obj/` conviven `<Proyecto>.hex` (de F7) y `CH32V203K8T6.hex` (de `make`).
- **MRS2 no muestra el menú *Terminal*.** El monitor serie y la terminal se abren desde la paleta de comandos (`Ctrl+Shift+P`). La pestaña *Output* solo muestra los registros de compilación y flasheo. Detalle en [linux-omarchy.md §8](docs/instalacion/linux-omarchy.md).
- **Solo un programa a la vez puede abrir el puerto serie.** Si el monitor de MRS2 está abierto, ni `picocom` ni Claude pueden leer.

## Cómo se estudian los proyectos `manual/`

Los proyectos de `firmware/manual/` los escribe el usuario para aprender. Claude explica, revisa y lee la placa, y solo escribe código si se le pide explícitamente. Cada proyecto tiene una **guía de estudio** en su `README.md`, como la de [`CLK_CH32V203K8T_v1a`](firmware/manual/CLK_CH32V203K8T_v1a/README.md): un paso por perilla, con el ciclo leer → predecir → escribir → flashear → verificar → comparar → responder → revisar → registrar.

Para leer el manual de referencia: está escrito para toda la familia (CH32V203 a CH32V317), y el chip de este proyecto es **`CH32V20x_D6`**. Si un bit o una sección tiene la nota *"Applied for…"* y la lista no incluye `CH32V20x_D6`, no aplica. Por ejemplo, `PLL2ON` y `PLL3ON` son solo de los modelos D8C.

## Hardware actual

| Elemento | Modelo |
|---|---|
| MCU | CH32V203K8T6 (RISC-V V4B, 64 KB flash, 20 KB SRAM) |
| Placa | CH32V203K-R0-1v0 (EVT oficial WCH) |
| Programador | WCH-LinkE R0-1v3, firmware 2.18, **modo RISC-V** (`1a86:8010`) |

Más detalles en [docs/hardware.md](docs/hardware.md).
