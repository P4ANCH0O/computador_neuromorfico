# Sesión 2026-10-03: relojes del CH32V203 y registros del RCC

Lo que se revisó y aprendió el sábado 3 de octubre de 2026, combinando la conversación con Claude Code y la bitácora automática de la sesión de la noche [L16]. El registro técnico resumido está en [docs/bitacora.md](../bitacora.md) (entrada 2026-10-03), y la guía para seguir estudiando en [`firmware/manual/CLK_CH32V203K8T_v1a/README.md`](../../firmware/manual/CLK_CH32V203K8T_v1a/README.md).

| | |
|---|---|
| **Objetivo** | Revisar la investigación del computador neuromórfico: entender los relojes del CH32V203K8T6 y empezar a reproducir a mano las "perillas" del reloj |
| **Proyecto** | `firmware/manual/CLK_CH32V203K8T_v1a` (lo escribe el usuario; Claude explica y revisa) |
| **Tarde** | Conversación con Claude. Primera captura a las 16:14; commits entre las 16:29 y las 20:25 |
| **Noche** | 22:41–23:35: 54 min, 40 min activos (74 %), según la bitácora automática [L16] |
| **Fuentes** | Manual de referencia CH32FV2x_V3xRM V2.5 [L10], datasheet CH32V203DS0 V2.8 [L11], código del SDK [L1], repo en GitHub |

---

## Resumen

1. Se repasó qué hace el proyecto de Claude `RelojHSI_CH32V203K8T` y cuáles son sus perillas.
2. Se creó el proyecto manual `CLK_CH32V203K8T_v1a`, se resolvió cómo ver la salida serie dentro de MRS2 y se escribió una guía de estudio paso a paso.
3. Se hizo el **paso 1a**: imprimir los registros del reloj con la configuración de la plantilla (cristal HSE ×12 = 96 MHz).
4. Se analizó la salida bit por bit hasta poder ubicar cada campo en la Figura 3-3 del manual. También se entendió para qué sirve cada pareja ON/RDY y cómo leer un manual escrito para toda la familia de chips.

---

## 1. Las perillas de `claude/RelojHSI`

Respecto de la plantilla, ese proyecto solo cambia dos cosas: `SYSCLK_FREQ_96MHz_HSI` en `system_ch32v20x.c` y un `main.c` nuevo.

- **Cómo mide sin cables:** TIM1, que va con el HSI, abre ventanas de 500 ms. El RTC, que va con el cristal dividido por 512, cuenta tics durante cada ventana. Así, `f_HSI = 8 MHz × 7812,5 / tics contados`.
- **Las perillas que mueve:**
  - `HSITRIM`, el ajuste fino del HSI;
  - el `BRR` de la UART, para encontrar dónde se rompe;
  - el HSE encendido o apagado, usando el LSI como regla.
- **El hallazgo:** con el cristal encendido, el HSI se acelera, y en el trim 18 **se engancha en fase** al cristal.

## 2. ¿Se pueden ver los relojes paso a paso, como en Vivado?

El usuario viene de SystemVerilog con Xilinx, donde se revisa el reloj y cada bloque en formas de onda. En un MCU no es igual:

- WCH no publica el RTL del chip, y los osciladores son analógicos. Ningún simulador digital reproduciría el enganche HSI↔HSE.
- Al detener la CPU con el depurador, solo se detiene la CPU. Los osciladores y el RTC siguen corriendo, y TIM1 también, salvo que se active `DBGMCU_TIM1_STOP`.

Hay tres niveles equivalentes:

| Qué ver | Equivalente en Vivado | Herramienta |
|---|---|---|
| Cómo se configura el árbol de relojes | Recorrer el esquemático | Depurador de MRS2 + registros RCC |
| La señal real en el tiempo | ILA | Analizador lógico + PulseView |
| El mecanismo idealizado | Testbench + formas de onda | Modelo en Verilog + GTKWave: **descartado por el usuario** |

## 3. Herramientas: MRS2, el puerto serie y el `Makefile`

- **MRS2 oculta la terminal.** No hay menú *Terminal* ni *View*, y el atajo ``Ctrl+Shift+` `` no funciona con el teclado `latam`. Todo se abre con `Ctrl+Shift+P`:
  - **`open serial terminal`** → `/dev/ttyACM0` es el monitor serie (✅ verificado);
  - `Terminal: Create New Terminal` es un shell (sin probar).
- **La pestaña *Output* no es una terminal:** muestra los registros de compilación y flasheo, y no se puede escribir en ella.
- **`/dev/ttyACM0` es el puerto, no un programa.** `picocom` y el monitor de MRS2 son dos programas que lo leen, y **solo uno puede tenerlo abierto a la vez**. Para que Claude lea la salida, hay que cerrar el monitor de MRS2.
- **El `Makefile` del repo no afecta a MRS2.** F7 compila con el `.cproject` y genera su propio `obj/makefile`, que dice "Do not edit" y usa rutas absolutas. F8 graba según el `.wvproj`. El `Makefile` solo lo usan `make` y `make flash` desde una terminal, con el mismo borrado, programación y verificación. Se agregó, y F8 siguió funcionando.
- **El problema de Flash** que el usuario recordaba del Blink de Claude se debía a la falta del `.wvproj`, no al `Makefile`.

## 4. El proyecto manual y su guía de estudio

- Se creó con el asistente de MRS2. El primer intento (`_v0`) quedó fuera del repo y se recreó como `_v1` dentro de `firmware/manual/`.
- **Paso 0 ✅:** la plantilla imprimió `SystemClk:96000000`, `ChipID:20320510` y `This is printf example`.
- La **guía de estudio** quedó en el [`README.md` del proyecto](../../firmware/manual/CLK_CH32V203K8T_v1a/README.md). Cada paso sigue el ciclo leer → predecir → escribir → flashear → verificar → comparar → responder → revisar → registrar. El plan tiene una perilla por paso, del 0 al 6.

## 5. Paso 1a: los registros con el reloj desde el cristal

A pedido del usuario, Claude escribió `imprimir_registros_reloj()` en `User/main.c` y después la comentó línea por línea. El usuario flasheó con F8 y obtuvo:

```
== Paso 1: registros del reloj ==
RCC_CTLR  = 0x03036e83
  HSION=1 HSIRDY=1 HSITRIM=16 HSICAL=110
  HSEON=1 HSERDY=1 PLLON=1 PLLRDY=1
RCC_CFGR0 = 0x0029040a
  SWS=2 (0=HSI 1=HSE 2=PLL)  PLLSRC=1 (0=HSI 1=HSE)  PLLMUL=10 (campo)
EXTEN_CTR.HSIPRE=0
```

## 6. Cómo se extrae un campo: `(registro & MÁSCARA) >> posición`

C no tiene sintaxis para tomar un rango de bits, como `ctlr[7:3]` en Verilog. Se hace en dos operaciones. Este es el ejemplo con `HSITRIM` (bits 7:3) y el valor medido:

```
ctlr          = 0000 0011 0000 0011 0110 1110 1000 0011   0x03036E83
RCC_HSITRIM   = 0000 0000 0000 0000 0000 0000 1111 1000   0x000000F8  ← la máscara
─────────────── AND: queda 1 solo donde los dos tienen 1
ctlr & máscara= 0000 0000 0000 0000 0000 0000 1000 0000   0x00000080  ← solo los bits 7:3
─────────────── >> 3: todo se corre 3 lugares a la derecha
resultado     = 0000 0000 0000 0000 0000 0000 0001 0000   0x10 = 16   ← HSITRIM = 16
```

| Línea | Máscara (bits) | `ctlr & máscara` | `>> n` | Resultado |
|---|---|---|---|---|
| `(ctlr & RCC_HSION) >> 0` | `0x00000001` (bit 0) | `0x00000001` | `>> 0`, no se mueve | 1 |
| `(ctlr & RCC_HSIRDY) >> 1` | `0x00000002` (bit 1) | `0x00000002` | `>> 1` | 1 |
| `(ctlr & RCC_HSITRIM) >> 3` | `0x000000F8` (bits 7:3) | `0x00000080` | `>> 3` | 16 |
| `(ctlr & RCC_HSICAL) >> 8` | `0x0000FF00` (bits 15:8) | `0x00006E00` | `>> 8` | 110 |

`(unsigned)` solo cambia el tipo para que coincida con `%u`. En este compilador, `uint32_t` es `long unsigned int`. Con los flags del proyecto no hay aviso; con `-Wall`, el compilador marca un error de formato.

## 7. Órdenes y avisos: los bits ON y RDY

| Bit | Quién lo escribe | Qué significa |
|---|---|---|
| **ON** (`HSION`, `HSEON`, `PLLON`) | Tú, desde el código (RW) | La orden: "enciéndete" |
| **RDY** (`HSIRDY`, `HSERDY`, `PLLRDY`) | El hardware (RO) | El aviso: "ya estoy estable" |

Es lo mismo que en un MMCM de Xilinx: `PLLON` es la entrada y `PLLRDY` es la salida **`LOCKED`**. El manual lo dice así: *"PLLRDY — 1: PLL locked"* [L10, pág. 42].

Encender no es instantáneo: el cristal tarda unos 2 ms y el PLL tarda en engancharse. Si el sistema cambiara al PLL antes de que esté enganchado, la CPU correría con un reloj inestable. Por eso el código da la orden y espera el aviso:

```c
RCC->CTLR |= RCC_PLLON;                      // orden: enciende el PLL
while((RCC->CTLR & RCC_PLLRDY) == 0) { }     // espera hasta que el hardware avise
```

## 8. Campos de un bit y campos de varios bits

- **Un bit** (`HSEON`, `PLLRDY`…): vale 0 o 1. Es un sí o un no.
- **Varios bits:** guardan un **número** que elige una opción, como el *select* de un mux.
  - `SW` tiene 2 bits porque el mux `SW` tiene 3 entradas: 0 = HSI, 1 = HSE, 2 = PLL.
  - `PLLMUL` tiene 4 bits: `1010` = 10 → ×12 (tabla de la pág. 44).
  - `HSITRIM` tiene 5 bits: posiciones de 0 a 31.

**`SWS=2` no significa "bit 2":** el campo de 2 bits vale 2 (binario `10`), y eso quiere decir PLL.

## 9. Cada campo sobre la Figura 3-3

La figura [L10, pág. 33] muestra las piezas; los registros son los cables de control, y no aparecen dibujados.

| En la Figura 3-3 | Campo | Registro, bits | Lo escribe | Valor en el 1a |
|---|---|---|---|---|
| Caja **8MHz HSI RC** | `HSION` / `HSIRDY` | CTLR 0 / 1 | tú / hardware | 1 / 1 |
| Dentro de la caja HSI | `HSITRIM` / `HSICAL` | CTLR 7:3 / 15:8 | tú / fábrica | 16 / 110 |
| Caja **3-25MHz HSE OSC** | `HSEON` / `HSERDY` | CTLR 16 / 17 | tú / hardware | 1 / 1 |
| Mux con **/2** bajo el HSI | `HSIPRE` | EXTEN_CTR 4 | tú | 0 (no importa: no se usa) |
| Mux **PLLXTPRE** | `PLLXTPRE` | CFGR0 17 | tú | 0 (HSE sin dividir) |
| Mux **PLLSRC** | `PLLSRC` | CFGR0 16 | tú | 1 (HSE) |
| Caja **PLLMUL** | `PLLMUL` | CFGR0 21:18 | tú | 1010 → ×12 |
| La caja del PLL (su ON/RDY no se dibuja) | `PLLON` / `PLLRDY` | CTLR 24 / 25 | tú / hardware | 1 / 1 |
| Mux **SW** | `SW` / `SWS` | CFGR0 1:0 / 3:2 | tú / hardware | 2 / 2 (PLL) |
| **HB prescaler** | `HPRE` | CFGR0 7:4 | tú | 0 → ÷1 |
| **PB1 prescaler** | `PPRE1` | CFGR0 10:8 | tú | 100 → ÷2 |
| **PB2 prescaler** | `PPRE2` | CFGR0 13:11 | tú | 0 → ÷1 |
| Mux **MCO[3:0]** | `MCO` | CFGR0 27:24 | tú | 0 → apagado |

El camino activo en el paso 1a:

```
HSE 8 MHz ──[PLLXTPRE=0: sin ÷2]──[PLLSRC=1: HSE]──► PLL ×12 ──[SW=2: PLL]──► SYSCLK 96 MHz ──► HCLK 96 MHz
HSEON=1                                              PLLMUL=1010                                 ├─► APB2 ÷1 = 96 MHz → USART1, TIM1, GPIOA
HSERDY=1                                             PLLON=1, PLLRDY=1                           └─► APB1 ÷2 = 48 MHz
```

## 10. El paso a paso: cómo se construyen `0x03036E83` y `0x0029040A`

Este es el orden en que `SetSysClockTo96_HSE()` mueve los bits desde el reset. Es lo mismo que se vería con el depurador (paso 1c):

| # | Qué pasa | Quién | `RCC_CTLR` | `RCC_CFGR0` | Efecto en la figura |
|---|---|---|---|---|---|
| 0 | Reset | hardware | `0x00006E83` | `0x00000000` | Solo el HSI encendido, `SW=0` → SYSCLK = HSI 8 MHz |
| 1 | `HSEON = 1` | tú | `0x00016E83` | | Arranca el cristal |
| 2 | Espera `HSERDY = 1` | hardware | `0x00036E83` | | Cristal estable (~2 ms) |
| 3 | `HPRE ÷1`, `PPRE2 ÷1`, `PPRE1 ÷2` | tú | | `0x00000400` | Prescalers |
| 4 | `PLLSRC = HSE`, `PLLMUL = ×12` | tú | | `0x00290400` | Arma el camino del PLL, todavía apagado |
| 5 | `PLLON = 1` | tú | `0x01036E83` | | Enciende el PLL |
| 6 | Espera `PLLRDY = 1` | hardware | `0x03036E83` ✅ | | PLL enganchado (`LOCKED`) |
| 7 | `SW = 2` | tú | | `0x00290402` | Pide al mux el PLL |
| 8 | Espera `SWS = 2` | hardware | | `0x0029040A` ✅ | El mux confirmó: SYSCLK = 96 MHz |

## 11. Hallazgos del paso 1a

1. **El registro es el código.** `0x0029040A` es el OR exacto de las macros que escribe `SetSysClockTo96_HSE()`: `RCC_PLLMULL12 | RCC_PLLSRC_HSE | RCC_PPRE1_DIV2 | RCC_SWS_PLL | RCC_SW_PLL`.
2. **El HSI sigue encendido con el cristal.** `SystemInit()` lo enciende (l. 113 de `system_ch32v20x.c`) y nadie lo apaga.
3. **La calibración está aunque no se use el HSI.** `HSICAL=110` y `HSITRIM=16` coinciden con los de RelojHSI.
4. **`SystemClk` no se mide, se calcula.** `SystemCoreClockUpdate()` da `HSE_VALUE × 12`, y `HSE_VALUE` es un `#define` de 8 000 000.
5. **Frente a la configuración HSI** de RelojHSI (`0x03006e83`), solo cambian `HSEON`/`HSERDY`, `PLLSRC` y `HSIPRE`.

## 12. Cómo leer el manual: está escrito para toda la familia

El manual cubre del CH32V203 al CH32V317. Por eso en la pág. 41 aparecen `PLL2ON`, `PLL2RDY`, `PLL3ON` y `PLL3RDY`, con la nota *"Applied for CH32F20x_D8C, CH32V30x_D8C, CH32V31x_D8C"*. Son PLL extra de los modelos con Ethernet y USB de alta velocidad. **El chip del proyecto es `CH32V20x_D6`**: así lo indican la nota de la Figura 3-3 y `startup_ch32v20x_D6.S`. En la medición, los bits 26–29 de `RCC_CTLR` están en 0.

| Si el bit o la sección… | Entonces |
|---|---|
| No tiene nota *"Applied for…"* | Vale para todos los chips: léelo |
| La nota **incluye** `CH32V20x_D6` (o `CH32V20x`) | Vale para el nuestro: léelo |
| La nota **no incluye** `CH32V20x_D6` | Sáltatelo |

## 13. Correcciones que hizo Claude durante la sesión

- Dijo primero que MRS2 traía la terminal visible y luego que no la tenía. La paleta de comandos mostró que existe, pero está oculta.
- Dijo que sin `(unsigned)` aparecen advertencias. Solo aparecen con `-Wall`.
- Dijo que el mismo `ChipID` probaba que era el mismo chip. El `ChipID` identifica el modelo y la revisión (`CH32V203K8T-0x203205x0`), no cada chip.

---

## Tiempo de la sesión de la noche (22:41–23:35)

Según la bitácora automática [L16]:

| Categoría | Tiempo | % |
|---|---:|---:|
| Terminal (conversación con Claude) | 19 min | 48 % |
| Programación / hardware (MRS2) | 11 min | 28 % |
| Lectura / investigación (manual y datasheet) | 6 min | 16 % |
| Otros | 3 min | 7 % |

| Bloque | Activo | Actividad principal |
|---|---:|---|
| 22:41–22:56 | 12 min | MRS2 con `CLK_CH32V203K8T_v1a`, repo en GitHub |
| 22:56–23:11 | 10 min | Terminal, manual de referencia y datasheet |
| 23:11–23:26 | 9 min | Terminal, MRS2 y manual de referencia |
| 23:26–23:35 | 9 min | MRS2 y manual de referencia |

## Resultados

- ✅ Paso 0 terminado: el proyecto quedó en el repo, con F8 y `make flash` funcionando y el monitor serie verificado.
- ✅ Paso 1a hecho y analizado: los registros con HSE se entienden bit por bit y se ubican en la Figura 3-3.
- ✅ Guía de estudio del proyecto manual.
- ⏳ El estudio del reloj **no está terminado**: falta el paso 1b (cambiar a HSI) y los pasos 2 a 6.

## Dificultades y cómo se resolvieron

| Dificultad | Cómo se resolvió |
|---|---|
| El proyecto se creó fuera del repo (`_v0`) | Se recreó con *Location* en `firmware/manual/` (`_v1`) |
| No se encontraba la terminal de MRS2 | `Ctrl+Shift+P` → `open serial terminal` |
| Claude no podía leer el puerto | El monitor de MRS2 lo tenía abierto; se cerró |
| Dudas sobre si el `Makefile` rompe F8 | No lo rompe: son dos sistemas de build independientes |
| No se entendía `(ctlr & RCC_HSITRIM) >> 3` | Equivalencia con `ctlr[7:3]` de Verilog y ejemplo con el valor medido |
| No se veía dónde entra cada bit en la figura | Mapa de campos sobre la Figura 3-3 y la secuencia de los bits paso a paso |
| `PLL2ON`/`PLL3ON` en la pág. 41 | Son de otros modelos: regla de las notas *"Applied for…"* |

## Próximos pasos

1. **Ejercicio del 1b:** predecir el hex completo de `RCC_CTLR` y `RCC_CFGR0` con HSI. Pista: solo cambian los bits que dependen de quién alimenta al PLL.
2. **Paso 1b:** en `system_ch32v20x.c`, comentar la línea 25 y descomentar la 32. Flashear y comparar.
3. Responder las preguntas del paso 1 en *Mis notas* de la guía. Por ejemplo: ¿qué imprimirá `SystemClk` si el HSI va a −0,55 %?
4. Opcional, paso 1c: recorrer `SetSysClockTo96_HSI()` con el depurador.
5. Después, el paso 2: el RTC contando el cristal.

La validación se hace en el hardware. La bitácora automática sugería "pruebas en hardware o simulación", pero la simulación se descartó.

## Notas del usuario

> He terminado de investigar el comportamiento del clk por hoy.

## Recursos consultados

- **Manual de referencia** [L10]: Figura 3-3 (pág. 33), `RCC_CTLR` (41–42), `RCC_CFGR0` (43–45), `EXTEN_CTR` (618–619).
- **Datasheet CH32V203DS0 V2.8** [L11].
- **Código del SDK** [L1]: `system_ch32v20x.c` (`SystemInit`, `SetSysClockTo96_HSE/HSI`, `SystemCoreClockUpdate`), `ch32v20x.h` (máscaras, l. 3886–3988), `ch32v20x_dbgmcu.c` (`ChipID`, l. 110).
- **Repo en GitHub** `P4ANCH0O/computador_neuromorfico`.
- **Commits del día:**

| Commit | Hora | Qué |
|---|---|---|
| `2ab8c95` | 16:29 | Proyecto `manual/CLK_CH32V203K8T_v1a` (paso 0) y monitor serie de MRS2 |
| `b376279` | 16:51 | `Makefile` multiplataforma |
| `fe9ffce` | 18:08 | Guía de estudio de las perillas del reloj |
| `8636910` | 19:59 | Paso 1a: registros del reloj con HSE |
| `5a9897f` | 20:25 | `main.c` comentado línea por línea |
