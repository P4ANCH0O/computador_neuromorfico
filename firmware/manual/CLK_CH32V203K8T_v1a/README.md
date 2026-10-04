# CLK_CH32V203K8T_v1a: guía de estudio de las perillas del reloj

Proyecto **manual**: el código lo escribes tú. La idea es reproducir, una perilla por paso, lo que hace el proyecto de Claude [`claude/RelojHSI_CH32V203K8T`](../../claude/RelojHSI_CH32V203K8T/README.md): medir el oscilador interno (HSI) usando el cristal (HSE) como regla.

- **Teoría:** [docs/conceptos/relojes-hsi-hse.md](../../../docs/conceptos/relojes-hsi-hse.md).
- **Manual de referencia:** `docs/CH32FV2x_V3xRM-V2.5-EN.pdf`. Las páginas que cita esta guía son las **del visor PDF**.
- **Implementación de referencia:** [`claude/RelojHSI_CH32V203K8T/User/main.c`](../../claude/RelojHSI_CH32V203K8T/User/main.c). Mírala **después** de escribir tu versión, no antes.

> Si MRS2 muestra caracteres raros en este archivo, es porque abre los archivos como GBK. Léelo en GitHub o en otro editor, o reábrelo como UTF-8 desde la barra inferior de MRS2 (`‹por confirmar›` el nombre exacto de esa opción).

---

## Cómo estudiar cada paso

Cada paso sigue el mismo ciclo:

1. **Leer** las páginas del manual que indica el paso.
2. **Predecir:** anota en papel qué valores esperas ver, **antes** de flashear.
3. **Escribir el código.** Lo haces tú: Claude no escribe `.c` ni `.h` en `firmware/manual/`.
4. **Compilar y flashear** con F7 y F8, o con `make flash`.
5. **Verificar:** lee la salida por el puerto serie y compárala con la tabla *Qué deberías ver*.
6. **Comparar** con la implementación de referencia de Claude.
7. **Responder** las *Preguntas para pensar* en la sección [Mis notas](#mis-notas).
8. **Revisar con Claude:** cierra el monitor serie de MRS2 y pídele que lea el puerto o que revise tu código.
9. **Registrar:** haz commit. Si se lo pides, Claude actualiza la bitácora y hace el commit.

Cada paso tiene siempre las mismas partes:

| Parte | Para qué |
|---|---|
| **Objetivo** | Qué vas a entender al terminar |
| **Lectura previa** | Páginas exactas del manual |
| **Parte a / parte b** | Antes y después de mover la perilla, para comparar |
| **Qué deberías ver** | Valores para verificar tu resultado |
| **Opcional: con el depurador** | Verlo línea por línea, como en una simulación de Vivado |
| **Preguntas para pensar** | Lo que hay que entender, no solo hacer funcionar |
| **Para comparar** | Dónde está la versión de Claude |

---

## Herramientas del flujo

| Qué | 🐧 Omarchy / Arch | 🪟 Windows |
|---|---|---|
| Compilar | F7 en MRS2, o `make` | F7, o `make` en Git Bash ⚠️ |
| Flashear | F8 en MRS2, o `make flash` | F8, o `make flash` en Git Bash ⚠️ |
| Ver la salida (115200) | MRS2: `Ctrl+Shift+P` → `open serial terminal` → `/dev/ttyACM0`, o `picocom -b 115200 /dev/ttyACM0` (salir con `Ctrl+A`, `Ctrl+X`) | MRS2 con el `COMx` del WCH-LinkE, o PuTTY ⚠️ |
| Que Claude lea la salida | Cierra el monitor de MRS2 (ícono de papelera) y avísale | — |

**Cuidados:**
- **Solo un programa a la vez puede abrir el puerto.** Mientras el monitor de MRS2 esté abierto, ni `picocom` ni Claude pueden leer.
- **Lo que se imprime una sola vez al arrancar se pierde** si abres el monitor después. Ábrelo primero y luego flashea o resetea.
- **Escribe los comentarios sin tildes ni ñ.** MRS2 abre los archivos como GBK, y los archivos de WCH usan CRLF: edítalos solo en MRS2.
- **En `obj/` hay dos `.hex`:** `CLK_CH32V203K8T_v1a.hex` lo genera F7 y `CH32V203K8T6.hex` lo genera `make`. Son dos sistemas de build independientes, y la placa queda con el último que flasheaste.
- **No toques `obj/makefile`:** lo genera MRS2 en cada F7. El `Makefile` de la raíz del proyecto es otro archivo, para la terminal.

---

## Mapa de pasos

| Paso | Perilla | Qué se debería ver | Estado |
|---|---|---|---|
| [0](#paso-0-crear-el-proyecto) | Ninguna (la plantilla) | `SystemClk:96000000` | ✅ 2026-10-03 |
| [1](#paso-1-la-fuente-del-reloj-del-sistema) | Fuente del reloj del sistema: HSE → HSI | `SWS=2`, `PLLSRC=0`, `HSITRIM=16`, `HSICAL` | ✅ 1a 2026-10-03 · 1b 2026-10-04 (`CLK_CH32V203K8T_v1b`) · 1c 2026-10-04 (`CLK_CH32V203K8T_v1c`): traza y depurador; con el depurador, `PLLRDY` ya vale 1 justo después de `PLLON=1` |
| [2](#paso-2-la-regla-el-rtc-contando-el-cristal) | La regla: el RTC contando el cristal | ~15 700 tics por `Delay_Ms(1000)` | ✅ 2026-10-04 (`CLK_projects/CLK_CH32V203K8T_v2`): 15 698–15 704 tics, −0,48 %; control: 15 625 exactos |
| [3](#paso-3-ventana-precisa-con-tim1) | Ventana de 500 ms con TIM1 | ~7850 tics por ventana → f_HSI | ✅ 2026-10-04 (`CLK_projects/CLK_CH32V203K8T_v3`): 7849–7853 tics, −0,49 % |
| [4](#paso-4-hsitrim) | `HSITRIM` de 0 a 31 | Una tabla como la de E2 | ✅ 2026-10-04 (`CLK_projects/CLK_CH32V203K8T_v4`): −4,01 % a +2,88 %, trim 18 enganchado |
| [5](#paso-5-el-brr-de-la-uart) | `BRR` de la UART | Dónde se rompe la UART | ✅ 2026-10-04 (`CLK_projects/CLK_CH32V203K8T_v5`): el WCH-LinkE aguanta −4,87 % a +6,16 % |
| [6](#paso-6-hse-encendido-y-apagado) | HSE encendido/apagado, con el LSI como regla | El enganche HSI↔HSE | ✅ 2026-10-04 (`CLK_projects/CLK_CH32V203K8T_v6`): el HSE acelera el HSI +194…+889 ppm; trim 18 al borde del enganche; MCO no influye |

Los 6 pasos están detallados.

---

## Paso 0: crear el proyecto

✅ Terminado el 2026-10-03.

- Proyecto creado con el asistente de MRS2, con *Location* en `firmware/manual/`. El primer intento quedó fuera del repo (`_v0` en `~/mounriver-studio-projects/`), y por eso este es `_v1`.
- La plantilla quedó sin cambios: el sistema corre a 96 MHz desde el **HSE** (`SYSCLK_FREQ_96MHz_HSE`).
- Se agregó el `Makefile` multiplataforma. No afecta a F7/F8.
- F8 y `make flash` funcionan. Por el puerto llegó:
  ```
  SystemClk:96000000
  ChipID:20320510
  This is printf example
  ```

---

## Paso 1: la fuente del reloj del sistema

**Objetivo:** ver en los registros qué cambia cuando el reloj del sistema pasa del cristal (HSE) al oscilador interno (HSI).

### Lectura previa

| Pág. | Qué buscar |
|---|---|
| **33** | Figura 3-3, el árbol de relojes (vale para CH32V20x_D6, nuestro chip). Sigue con el dedo dos caminos: HSI → PLL → SYSCLK, y HSE → PLL → SYSCLK. ¿Dónde está el multiplexor que elige entre ellos? |
| **41–42** | `RCC_CTLR`: bits de encendido y "listo" de cada oscilador, más `HSITRIM` y `HSICAL` |
| **43–45** | `RCC_CFGR0`: `SW`/`SWS` (quién maneja el sistema), `PLLSRC`, `PLLMUL` (la tabla de multiplicadores está en la 44) |
| **618–619** | `EXTEN_CTR`: el bit `HSIPRE` |

### 1a. Imprimir los registros sin cambiar el reloj (sigue en HSE)

En tu `main.c`, después de los `printf` de la plantilla:

1. **Imprime en hexadecimal** `RCC->CTLR` y `RCC->CFGR0`, con el mismo formato con que la plantilla imprime el `ChipID`.
2. **Separa cada campo.** Las máscaras están en `Peripheral/inc/ch32v20x.h`, entre las líneas 3886 y 3965. Un campo se extrae con `(registro & MÁSCARA) >> posición`, donde la posición es el bit más bajo del campo:

| Registro | Campos para imprimir | Máscaras en `ch32v20x.h` |
|---|---|---|
| `RCC->CTLR` | `HSION`, `HSIRDY`, `HSITRIM` (bits 7:3), `HSICAL` (15:8), `HSEON`, `HSERDY`, `PLLON`, `PLLRDY` | `RCC_HSION`, `RCC_HSITRIM`, `RCC_HSICAL`, `RCC_HSEON`, `RCC_PLLON`… |
| `RCC->CFGR0` | `SWS` (3:2), `PLLSRC` (16), `PLLMUL` (21:18) | `RCC_SWS`, `RCC_PLLSRC`, `RCC_PLLMULL` |
| `EXTEN->EXTEN_CTR` | `HSIPRE` | `EXTEN_PLL_HSI_PRE` |

3. **Antes de flashear,** anota qué valores esperas según el manual. Después flashea y compara.

**Consejo:** al imprimir con `%u` o `%x`, convierte cada valor a `(unsigned)`. En este compilador, `uint32_t` es `long unsigned int`: mide lo mismo que `unsigned int` (32 bits), pero es otro tipo. Con los flags actuales del proyecto no aparece ningún aviso. Con `-Wall`, el compilador lo marca como error de formato (`-Wformat`). La conversión deja el tipo correcto en cualquier caso.

**Código comentado:** `User/main.c` tiene cada línea del paso 1a comentada. El encabezado de `imprimir_registros_reloj()` explica, con el valor medido `0x03036E83`, cómo se extrae un campo en tres pasos: AND con la máscara, corrimiento y conversión.

### 1b. Mover la perilla: de HSE a HSI

En `User/system_ch32v20x.c`:
- comenta la **línea 25**: `#define SYSCLK_FREQ_96MHz_HSE  96000000`;
- descomenta la **línea 32**: `//#define SYSCLK_FREQ_96MHz_HSI  96000000`.

Compila, flashea y compara con lo que obtuviste en 1a.

> Hecho el 2026-10-04 en un proyecto aparte, [`CLK_CH32V203K8T_v1b`](../CLK_CH32V203K8T_v1b/), para conservar el 1a en este proyecto. Resultado: `RCC_CTLR = 0x03006e83`, `RCC_CFGR0 = 0x0028040a`, `HSIPRE = 1`. Respecto del 1a solo cambian 4 bits: `HSEON`, `HSERDY`, `PLLSRC` y `HSIPRE`. El detalle está en la bitácora.

### Qué deberías ver

| Campo | Con HSE (1a) | Con HSI (1b) |
|---|---|---|
| `HSEON` / `HSERDY` | 1 / 1 | 0 / 0 |
| `PLLSRC` | 1 (HSE) | 0 (HSI) |
| `HSIPRE` | no importa | 1 |
| `SWS` | 2 (PLL) | 2 (PLL) |
| `PLLMUL` | `1010` → ×12 | `1010` → ×12 |
| `HSITRIM` / `HSICAL` | 16 / el de tu chip | 16 / el de tu chip (en el proyecto de Claude dio 110) |

### Opcional: con el depurador

Pon un breakpoint en `SetSysClockTo96_HSI()` (línea 874 de `system_ch32v20x.c`) y entra a depurar. Avanza línea por línea mirando `RCC_CTLR` y `RCC_CFGR0` en la vista de registros de periféricos: verás `PLLON`, luego `PLLRDY`, luego `SW` y al final `SWS`. `‹por confirmar›` cómo se llama esa vista en MRS2.

> **Paso 1c, listo en [`CLK_CH32V203K8T_v1c`](../CLK_CH32V203K8T_v1c/)** (2026-10-04). Es el 1b más una **traza**: `SetSysClockTo96_HSI()` guarda los registros después de cada paso, y `main()` los imprime como tabla. Ahí la función empieza en la **l. 898** y la primera instrucción está en la **l. 900**. En el depurador puedes agregar `traza_reloj` y `traza_n` al panel Watch, en lugar de buscar la vista de registros. Lo más interesante es comparar la fila 4 de la traza (`PLLON=1`, `PLLRDY=0`: el PLL tardó 184 vueltas en engancharse) con lo que ves al avanzar paso a paso.

> **1c con el depurador, hecho el 2026-10-04** por Claude, desde la terminal, con el mismo proyecto v1c (no hizo falta uno nuevo). Usó OpenOCD y GDB con el guion [`depurar_1c.gdb`](../../claude/CLK_projects/CLK_CH32V203K8T_v1c/depurar_1c.gdb), que avanza con `next` desde la l. 900 hasta la l. 936 e imprime `RCC_CTLR`, `RCC_CFGR0` y `EXTEN_CTR` después de cada línea. El detalle está en la bitácora.
>
> | Después de ejecutar | `RCC_CTLR` | `RCC_CFGR0` | Qué cambió |
> |---|---|---|---|
> | l. 901 (`HSIPRE`) | `0x00006e83` | `0x00000000` | `HSIPRE` 0 → 1 |
> | l. 905–909 (prescalers) | `0x00006e83` | `0x00000400` | `PPRE1` = ÷2 |
> | l. 913–915 (PLL) | `0x00006e83` | `0x00280400` | `PLLMUL` = `1010` (×12), `PLLSRC` = 0 |
> | **l. 919 (`PLLON`)** | **`0x03006e83`** | `0x00280400` | **`PLLON` y `PLLRDY` aparecen juntos** |
> | **l. 928–929 (`SW`)** | `0x03006e83` | **`0x0028040a`** | **`SW` = 2 y `SWS` = 2 aparecen juntos** |
>
> | | Corriendo libre (traza por la serie) | Con el depurador |
> |---|---|---|
> | Fila 4 (`PLLON=1`) | `0x01006e83`: `PLLRDY` = 0 | `0x03006e83`: `PLLRDY` = 1 |
> | Vueltas esperando `PLLRDY` | 184 | 0 |
> | Vueltas esperando `SWS` | 0 | 0 |
>
> **El depurador detiene la CPU, no los relojes.** Entre un `next` y el siguiente, la CPU queda detenida mientras el PLL sigue andando, así que se engancha durante la pausa. Corriendo libre, el enganche toma 184 vueltas del `while` (7 instrucciones a 8 MHz, del orden de 0,2 ms; es una estimación, no se midió). En una simulación de Vivado el tiempo se detiene para todo el circuito; en el chip real, solo para la CPU. Por eso la traza del 1c no sobra: el depurador no puede mostrar `PLLRDY = 0`.
>
> **Cómo hacerlo tú:**
> - **En la terminal** (🐧 ✅): en una terminal, `openocd-mrs2-riscv`. En otra, en la carpeta del v1c: `make`, `make flash` y `/opt/wch/mounriver-studio-toolchain-riscv-gcc/bin/riscv-none-embed-gdb -q -batch -x ../../claude/CLK_projects/CLK_CH32V203K8T_v1c/depurar_1c.gdb`. Al terminar, cierra OpenOCD con `Ctrl+C`. Para que el chip vuelva a correr solo: `openocd-mrs2-riscv -c init -c wlink_reset_resume -c exit`. Después, `make clean`. También puedes escribir los comandos del guion a mano, sin `-batch`, para ir línea por línea.
> - **En MRS2** (⚠️ sin probar): pon un breakpoint en la l. 900 de `User/system_ch32v20x.c`, entra a depurar y avanza con *Step Over*. En el panel Watch, agrega `traza_n`, `traza_reloj`, `*(unsigned*)0x40021000` (`RCC_CTLR`) y `*(unsigned*)0x40021004` (`RCC_CFGR0`).
>
> ⚠️ **Cuidado con cortar una sesión de depuración.** La primera corrida de GDB se abortó con el programa corriendo, y quedó escrito un `c.ebreak` (`0x9002`) en la flash, en dos direcciones donde había breakpoints: 0x450, la llamada de la fila 0, y 0x52c, el retorno de `SystemInit()`. Desde ahí la fila 0 desapareció de la traza, y el chip, corriendo solo, caía en una excepción de breakpoint (`mcause` = 3, `mepc` = 0x450) y no imprimía nada. Se detecta con `compare-sections .text` en GDB (el guion lo hace al final) y se arregla volviendo a flashear.

### Preguntas para pensar

1. ¿Por qué `SystemClk` sigue diciendo `96000000` en los dos casos? Lee `SystemCoreClockUpdate()` (línea 130 de `system_ch32v20x.c`): ¿mide la frecuencia o la calcula?
2. `SetSysClockTo96_HSI()` usa `RCC_PLLSRC_HSI_Div2`, o sea, HSI dividido por 2 → 4 MHz × 12 = 48 MHz. ¿Por qué el sistema termina igual en 96 MHz? ¿Qué línea lo evita?
3. Con la configuración HSI, ¿el cristal está encendido? Y con la configuración HSE, ¿el HSI se apaga?

### Para repasar

La explicación completa del paso 1a está en [docs/bitacoras_de_sesiones_/README.md](../../../docs/bitacoras_de_sesiones_/README.md), secciones 6 a 12: cómo extraer un campo, los bits ON/RDY, cada campo sobre la Figura 3-3, cómo se construye el registro paso a paso, y cómo leer el manual de la familia.

### Para comparar

`e1_estado()` en `claude/RelojHSI_CH32V203K8T/User/main.c`. Allí, con HSI y `MCO = HSI` activado, los registros crudos dieron `RCC_CTLR = 0x03006e83` y `RCC_CFGR0 = 0x0528040a` (sin MCO serían `0x0028040a`).

---

## Paso 2: la regla, el RTC contando el cristal

**Objetivo:** tener una regla de tiempo que no dependa del HSI y hacer tu primera medición del HSI.

### La idea

Dos relojes miden el mismo intervalo:

```
HSI ─► PLL ×12 ─► HCLK 96 MHz ─► SysTick (HCLK/8) ─► Delay_Ms(1000)   ← "1 segundo según el HSI"
HSE 8 MHz ─► ÷512 ─► RTCCLK 15 625 Hz ─► contador del RTC             ← la regla (el cristal)
```

`Delay_Ms(1000)` cuenta 12 000 000 tics del SysTick, calculados con el valor **nominal** de `SystemCoreClock` (`Debug/debug.c`: `p_ms = SystemCoreClock / 8000`). Si el HSI fuera exacto, durante ese "segundo" el RTC avanzaría **15 625** tics. Si el HSI va lento, el segundo dura más y el RTC cuenta más:

```
f_HSI = 8 MHz × 15 625 / tics contados        (1 tic de error = 64 ppm)
```

### Lectura previa

| Pág. | Qué buscar |
|---|---|
| 38 | §3.3.5.3, el reloj del RTC (`RTCCLK`): de dónde puede venir |
| 27 | `PWR_CTLR`, bit `DBP`: sin él, los registros del dominio de respaldo (RTC y `RCC_BDCTLR`) no se pueden escribir |
| 31 | §3.2.3, reset del dominio de respaldo. Ojo: ese dominio **no** se borra con el reset normal ni al flashear |
| 55–56 | `RCC_BDCTLR`: `BDRST`, `RTCEN` y `RTCSEL`. Lee la nota de `RTCSEL` en la pág. 56: con `11` el HSE se divide por 512 o por 128 según el lote del chip, y **una vez elegida la fuente no se puede cambiar** hasta resetear el dominio de respaldo |
| 73 | `RTC_CTLRL`: `RSF` (registros sincronizados), `RTOFF` (última escritura terminada) y `CNF` (modo configuración) |
| 74–75 | `RTC_PSCR` (prescaler) y `RTC_CNT` (contador) |

### Proyecto

Crea `CLK_CH32V203K8T_v2` con el asistente de MRS2, con *Location* en `firmware/manual/`. Copia el `main.c` y el `system_ch32v20x.c` de `_v1b` (reloj del sistema desde el HSI) y el `Makefile`.

> Hecho el 2026-10-04 en [`CLK_projects/CLK_CH32V203K8T_v2`](../CLK_projects/CLK_CH32V203K8T_v2/), la carpeta donde se agrupan los proyectos CLK desde el `v2`. A pedido del usuario, Claude escribió el código. El resultado está al final de este paso.

### 2a. Encender la regla: una función `rtc_init()`

En este orden. Cada paso indica el bit y la función del SDK; el código lo escribes tú.

| # | Qué | Bit | Función del SDK |
|---|---|---|---|
| 1 | Dar reloj a las interfaces PWR y BKP (bus APB1) | `RCC_APB1PCENR` | `RCC_APB1PeriphClockCmd()` |
| 2 | Abrir el dominio de respaldo | `PWR_CTLR.DBP = 1` | `PWR_BackupAccessCmd()` |
| 3 | Resetear el dominio de respaldo, para poder elegir `RTCSEL` | `RCC_BDCTLR.BDRST` | `BKP_DeInit()` |
| 4 | Encender el cristal **sin** usarlo como reloj del sistema, y esperar a que esté listo, con un límite de tiempo por si no hay cristal | `HSEON`, `HSERDY` | `RCC_HSEConfig()`, `RCC_GetFlagStatus(RCC_FLAG_HSERDY)` |
| 5 | Elegir el HSE dividido como reloj del RTC | `RTCSEL = 11` | `RCC_RTCCLKConfig(RCC_RTCCLKSource_HSE_Div128)`: el nombre dice 128, pero tu chip divide por 512 |
| 6 | Encender el RTC | `RTCEN = 1` | `RCC_RTCCLKCmd()` |
| 7 | Esperar la sincronización y la última escritura | `RSF`, `RTOFF` | `RTC_WaitForSynchro()`, `RTC_WaitForLastTask()` |
| 8 | Prescaler 0: el contador avanza con cada tic de `RTCCLK`, y esperar otra vez a `RTOFF` | `RTC_PSCR = 0` | `RTC_SetPrescaler()`, `RTC_WaitForLastTask()` |

Al final, imprime `RCC->BDCTLR` y `RCC->CTLR`, y separa sus campos con la técnica del paso 1.

### 2b. Medir: el primer número del HSI

En un lazo: lee `RTC_GetCounter()`, llama a `Delay_Ms(1000)`, vuelve a leer el contador e imprime la diferencia y la `f_HSI` calculada. Piensa dónde va el `printf`.

### 2c. Opcional: experimento de control

Haz lo mismo con el reloj del sistema desde el cristal, con la configuración de `_v1a`. La regla se mide a sí misma: debería dar 15 625 ± 1. Si da eso, el método está validado.

**Trampa:** `RCC_HSEConfig(RCC_HSE_ON)` primero **apaga** `HSEON` y después lo vuelve a encender (`ch32v20x_rcc.c`). El manual no dice que el hardware lo impida cuando el cristal ya es el reloj del sistema. En el control, llámala solo si `HSERDY` todavía está en 0.

### Qué deberías ver

| | Valor esperado |
|---|---|
| `RCC_BDCTLR` | `RTCSEL = 3` (`11`), `RTCEN = 1` |
| `RCC_CTLR` | `HSEON = 1`, `HSERDY = 1`, pero con `PLLSRC = 0` y `SWS = 2`: el cristal está encendido, pero no maneja el sistema |
| Tics por "segundo" (2b) | Unos **15 700**, no 15 625. Varían ±1–2 entre lecturas |
| `f_HSI` | ≈ 7,96 MHz (≈ −0,5 %) |
| Tics por segundo (2c, control) | 15 625 ± 1 |

### Opcional: con el depurador

Detén la CPU y mira el contador en el panel Watch: `RTC_CNTL` está en `*(unsigned short *)0x4000281C`, y `RTC_CNTH` en `0x40002818` (`RTC_BASE = 0x40002800`, `ch32v20x.h` l. 829). Avanza una línea y vuelve a mirar: ¿qué le pasó al contador mientras la CPU estaba detenida?

### Preguntas para pensar

1. ¿Por qué no da 15 625? ¿Quién mide a quién?
2. ¿Por qué hay que resetear el dominio de respaldo (paso 3) cada vez que arranca el programa? Lee la nota de `RTCSEL` y piensa qué pasa al flashear de nuevo.
3. La constante se llama `_HSE_Div128`, pero da 15 625 tics por segundo: es ÷512. ¿Cómo lo detecta el código de Claude? Mira el registro `0x40022030` en `rtc_init()`.
4. ¿Dónde pones el `printf` para que su tiempo no entre en la medición? (A 115 200 baudios, 25 caracteres tardan unos 2 ms: unos 34 tics.)
5. **Trampa para el paso 6:** al encender el cristal para usarlo de regla, ¿cambia el HSI que estás midiendo?

### Para comparar

`rtc_init()` (l. 243) y `esperar_flag()` (l. 218) en `claude/RelojHSI_CH32V203K8T/User/main.c`.

### Resultado (2026-10-04, `CLK_projects/CLK_CH32V203K8T_v2`)

- **2a:** el cristal arrancó en ~2 ms. `RCC_BDCTLR = 0x00008300`: `RTCSEL = 3` y `RTCEN = 1`. `RCC_CTLR = 0x03036e83`, con `PLLSRC = 0` y `SWS = 2`: el cristal está encendido, pero el sistema sigue en el HSI.
- **2b:** entre **15 698 y 15 704 tics** por "segundo". El promedio de 16 mediciones es **f_HSI ≈ 7 961 560 Hz (−0,48 %)**.
- **2c (control, con el reloj del sistema desde el cristal):** **15 625 tics exactos** en las 10 mediciones. El método está validado: el tiempo extra de leer el RTC y de llamar a `Delay_Ms` es menor que un tic (64 µs), así que la variación de ±3 tics del 2b viene del propio HSI.
- El proyecto `claude/RelojHSI` midió −0,55 % el 2026-10-02 con otro método, también con el cristal encendido. La diferencia de unos 700 ppm todavía no está explicada: puede ser deriva térmica o de alimentación entre días, o el método. Los pasos 3 y 6 sirven para averiguarlo.

---

## Paso 3: ventana precisa con TIM1

**Objetivo:** reemplazar `Delay_Ms` por una ventana de tiempo hecha por **hardware**. TIM1 avisa con una interrupción cada 500 ms "según el HSI", y en cada aviso se lee cuánto avanzó el RTC. Las mediciones quedan una detrás de otra, sin huecos, y la CPU no se queda esperando en un lazo.

### La idea

```
HSI → PLL ×12 → PCLK2 = 96 MHz → TIM1: PSC ÷ 9600 → 10 kHz (tic de 100 µs) → cuenta 0 … 4999 → actualización cada 500 ms
                                                                                         │ interrupción TIM1_UP
HSE 8 MHz → ÷ 512 → RTC_CNT (15 625 tics/s) ────────────────── la rutina lee RTC_CNT ◄──┘
```

```
T_ventana = (PSC + 1) × (ARR + 1) × (RPTCR + 1) / TIMxCLK
f_HSI     = 8 MHz × 7812,5 / tics por ventana        (1 tic = 128 ppm)
```

**Por qué importa:** es el mismo método que usó `claude/RelojHSI`, que midió −0,55 % el 2026-10-02, mientras que el paso 2 dio −0,48 %. Si el paso 3 da −0,48 %, la diferencia era deriva entre días; si da −0,55 %, la causa es el método.

### Lectura previa

| Pág. | Qué buscar |
|---|---|
| 213 | §14.2.2.1, el reloj interno `CK_INT`: en TIM1 es TIMxCLK, que la lámina 4 del esquema lógico muestra como PCLK2 × 1 porque PPRE2 = ÷1 |
| 214 | §14.2.3, el contador: el prescaler divide por **PSC + 1**, el contador va de 0 a ATRLR y existe un contador de repetición. Un valor nuevo de PSC se aplica recién en el siguiente evento de actualización |
| 223 | `TIMx_CTLR1`: `CEN` (bit 0) arranca el contador; `ARPE` (bit 7) |
| 228 | `TIMx_DMAINTENR`: `UIE` (bit 0) habilita la interrupción de actualización |
| 230 | `TIMx_INTFR`: `UIF` (bit 0) es la bandera de actualización; se borra escribiendo 0 |
| 231 | `TIMx_SWEVGR`: `UG` genera un evento de actualización por software |
| 238–239 | `TIMx_PSC`, `TIMx_ATRLR` y `TIMx_RPTCR` |
| 220 | §14.3.12: con el depurador, el timer sigue corriendo o se detiene según el módulo DBG (`DBGMCU_TIM1_STOP`) |
| 53 | `RCC_APB2PCENR.TIM1EN` (bit 11) |

### Proyecto

Crea `CLK_CH32V203K8T_v3` con el asistente de MRS2, con *Location* en `firmware/manual/CLK_projects/`. Copia el `main.c` y el `system_ch32v20x.c` del `v2`: ya traen el reloj del sistema desde el HSI y `rtc_init()`. Copia también el `Makefile`.

> Hecho el 2026-10-04 en [`CLK_projects/CLK_CH32V203K8T_v3`](../CLK_projects/CLK_CH32V203K8T_v3/). A pedido del usuario, Claude escribió el código. El resultado está al final de este paso.

### 3a. Configurar TIM1: una función `tim1_ventana_init()`

| # | Qué | Bit o registro | Función del SDK |
|---|---|---|---|
| 1 | Darle reloj a TIM1 | `APB2PCENR.TIM1EN` [11] | `RCC_APB2PeriphClockCmd(RCC_APB2Periph_TIM1, ENABLE)` |
| 2 | Tic de 100 µs: PSC = PCLK2 / 10 000 − 1 = 9599. Calcúlalo con `RCC_GetClocksFreq()`, no lo escribas a mano | `TIMx_PSC` | `TIM_TimeBaseInit()`, campo `TIM_Prescaler` |
| 3 | Ventana de 5000 tics: **ARR = 5000 − 1 = 4999** | `TIMx_ATRLR` | campo `TIM_Period` |
| 4 | Sin repetición, cuenta ascendente, sin división de reloj | `RPTCR = 0`, `CTLR1` | `TIM_RepetitionCounter = 0`, `TIM_CounterMode_Up`, `TIM_CKD_DIV1` |
| 5 | **Borrar `UIF`:** `TIM_TimeBaseInit()` escribe `UG` en `SWEVGR` para cargar el PSC (`ch32v20x_tim.c`), y eso deja `UIF = 1`. Si no se borra, la interrupción salta apenas se habilita | `TIMx_INTFR.UIF` | `TIM_ClearITPendingBit(TIM1, TIM_IT_Update)` |
| 6 | Habilitar la interrupción en el timer y en el controlador de interrupciones (PFIC). El canal es `TIM1_UP_IRQn` = 41 (`ch32v20x.h`) | `DMAINTENR.UIE` | `TIM_ITConfig()`, `NVIC_Init()` |
| 7 | Tomar la primera lectura del RTC y arrancar el contador | `CTLR1.CEN` | `RTC_GetCounter()`, `TIM_Cmd(TIM1, ENABLE)` |

### 3b. La rutina de interrupción `TIM1_UP_IRQHandler()`

- Declárala con el atributo propio de WCH, igual que las de `User/ch32v20x_it.c`: `__attribute__((interrupt("WCH-Interrupt-fast")))`.
- Hace solo cuatro cosas: lee `RTC_GetCounter()`, guarda la diferencia con la lectura anterior en una variable `volatile`, cuenta una ventana más y borra `UIF`.
- **No imprimas dentro de la interrupción.** Cada línea de `printf` tarda unos 2 ms a 115 200 baudios, y la rutina tiene que ser corta.
- Se puede usar `RTC_GetCounter()` dentro de la interrupción: la versión de WCH lee `CNTH` y `CNTL` varias veces para no equivocarse cuando `CNTL` da la vuelta, cada 65 536 tics (≈ 4,2 s) (`ch32v20x_rtc.c`).

### 3c. `main()`: esperar cada ventana e imprimir

Espera a que cambie el contador de ventanas. **Descarta la primera ventana**, calcula `f_HSI` de cada una y el promedio acumulado, e imprime, todo fuera de la interrupción.

### Qué deberías ver

| | Valor esperado |
|---|---|
| Tics por ventana | Unos **7850**, alternando entre dos valores vecinos (7812,5 si el HSI fuera exacto) |
| `f_HSI` | ≈ 7,96 MHz (≈ −0,48 % si no hubo deriva desde el paso 2) |
| Promedio | Converge a ±10 ppm en unos 10 s |

### Opcional: con el depurador

Pon un breakpoint dentro de `TIM1_UP_IRQHandler()`. Cuando se detenga, mira el contador del RTC en el panel Watch (`*(unsigned short *)0x4000281C`) y avanza: ¿qué le pasa a la medición de esa ventana mientras la CPU está detenida?

### Preguntas para pensar

1. ¿Por qué el auto-reload es N − 1 y no N? El ejemplo oficial de WCH usa `TIM_Period = 10000`, lo que da 10 001 tics por ventana: un error de 100 ppm.
2. ¿Por qué hay que descartar la primera ventana?
3. ¿Por qué los tics por ventana alternan entre dos valores? ¿Qué pasaría con ventanas de 1 s (15 625 tics esperados)?
4. ¿Qué gana el paso 3 respecto del paso 2? Piensa en quién mide el tiempo, si hay huecos entre mediciones y qué hace la CPU mientras tanto.
5. ¿Por qué no se imprime dentro de la interrupción?
6. Si el resultado coincide con el paso 2 y no con RelojHSI, ¿qué explicaría los ~700 ppm de diferencia?

### Para comparar

En `claude/RelojHSI_CH32V203K8T/User/main.c`: `TIM1_UP_IRQHandler` (l. 57), `esperar_ventana()` (l. 74), `medir_cuentas()` (l. 92), `hsi_hz()` (l. 106) y `tim1_ventana_init()` (l. 290).

### Resultado (2026-10-04, `CLK_projects/CLK_CH32V203K8T_v3`)

- **Configuración leída del timer:** `PSC = 9599` y `ATRLR = 4999`, o sea ventanas de 5000 tics de 100 µs (500 ms). El valor esperado con un HSI exacto es 7812,5 tics.
- **25 ventanas:** entre **7849 y 7853 tics** (−0,47 % a −0,52 %). El promedio de 12,5 s da **f_HSI ≈ 7 960 567 Hz (−0,49 %)**.
- **Coincide con el paso 2 (−0,48 %),** que usa otro método. Con las mismas ventanas de TIM1 que `claude/RelojHSI` no aparece su −0,55 %, así que **los ~700 ppm de diferencia no vienen del método**. Quedan dos explicaciones posibles: deriva entre días, o algo propio de RelojHSI, que tenía activa la salida MCO = HSI en PA8.
- **Observación:** en los primeros ~6 s el HSI se acelera (de 7853 a ~7850 tics por ventana), y el paso 2 mostró la misma tendencia. Puede ser el calentamiento del chip después del reset o el efecto del cristal recién encendido. No está comprobado.

---

## Paso 4: `HSITRIM`

**Objetivo:** girar la primera perilla que **cambia la frecuencia** del HSI y medir cada una de sus 32 posiciones con la regla de los pasos 2 y 3.

### La idea

```
HSICAL (de fábrica, solo lectura) ─┐
                                   ├─(+)─► ajuste del RC interno ─► HSI ─► PLL ×12 ─► … ─► TIM1: ventanas de 500 ms "según el HSI"
HSITRIM[4:0] (tú: 0 … 31) ─────────┘                                                                  │
                                                         RTC (cristal) cuenta los tics de cada ventana ◄┘
```

Para cada valor de `HSITRIM`: cambiarlo, esperar a que cierre la ventana en curso (que quedó mezclada), medir 2 ventanas completas y anotar f_HSI. El resultado es una **curva**: la frecuencia del HSI en función de la posición de la perilla.

### Lectura previa

| Fuente | Qué buscar |
|---|---|
| RM pág. 35–36 | §3.3.2: calibración de fábrica (se carga en `HSICAL` en cada reset) y ajuste del usuario con `HSITRIM` |
| RM pág. 41–42 | `RCC_CTLR`: `HSITRIM[7:3]` se **suma** a `HSICAL[15:8]`. El manual dice que con el valor por defecto (16) el HSI queda en 8 MHz ±0,25 %, y que cada paso son "unos 20 kHz" |
| Esquema lógico, láminas 3 y 5 | Dónde entra `HSITRIM` en el oscilador y en qué bits del registro está |
| Guía de conceptos, pasos 2 y 10 | Cómo funciona un oscilador RC, y la tabla E2 que midió `claude/RelojHSI` |

### Proyecto

Crea `CLK_CH32V203K8T_v4` con el asistente, con *Location* en `firmware/manual/CLK_projects/`. Copia el `main.c` y el `system_ch32v20x.c` del `v3`, que ya traen la regla completa (RTC más ventanas de TIM1), y el `Makefile`.

> Hecho el 2026-10-04 en [`CLK_projects/CLK_CH32V203K8T_v4`](../CLK_projects/CLK_CH32V203K8T_v4/). A pedido del usuario, Claude escribió el código. El resultado está al final de este paso.

### 4a. Mover la perilla de a un paso: `trim_ir_a(destino)`

- Función del SDK: `RCC_AdjustHSICalibrationValue(valor)`. Lee `RCC_CTLR`, borra los bits 7:3 y escribe el valor nuevo (`ch32v20x_rcc.c`).
- Recorre de **a un paso** hasta el destino, con una pausa corta (unos 2 ms) entre cada uno. Es una precaución para que el PLL, que está multiplicando ese mismo HSI, siga el cambio sin saltos grandes. El manual no lo exige; es lo que hizo `claude/RelojHSI`.
- Guarda el valor actual en una variable. Al arrancar, léelo de `RCC_CTLR` (bits 7:3).

### 4b. El barrido: de 0 a 31

Para cada trim:
1. `trim_ir_a(t)`.
2. `esperar_ventana()` una vez, y **descártala**: empezó antes del cambio.
3. Suma los tics de 2 ventanas completas y guárdalos en una tabla.

Son unos 32 × 1,5 s ≈ 48 s. Conviene **imprimir la tabla al final** y no durante el barrido: así la UART no depende del trim que estás midiendo. Si la UART aguanta esos cambios es justamente la pregunta del paso 5.

### 4c. La tabla y el mejor trim

Imprime una fila por trim con los tics, f_HSI, el error en ppm y en %, y el **paso**: cuántos Hz cambió respecto del trim anterior. Marca el trim de fábrica (16) y el más cercano a 8 MHz. Al final, deja la perilla en ese mejor valor y sigue midiendo con el promedio, como en el paso 3.

### Qué deberías ver

Los valores son de referencia: los midió `claude/RelojHSI` el 2026-10-02, y desde entonces el chip se corrió unos +600 ppm.

| | Valor aproximado |
|---|---|
| Trim 0 | ≈ 7,67 MHz (≈ −4 %) |
| Trim 16 (fábrica) | ≈ 7,96 MHz (≈ −0,5 %) |
| Trim 31 | ≈ 8,22 MHz (≈ +2,8 %) |
| Paso promedio | ≈ 17,7 kHz, **no uniforme** (de ~10 a ~26 kHz) |
| Trim 18 | **Algo raro:** da casi exactamente 8 MHz. La explicación está en el paso 6 |

### Opcional: con el depurador

Detén el programa después de un `trim_ir_a()` y mira `RCC_CTLR` en el panel Watch (`*(unsigned int *)0x40021000`). Los bits 7:3 tienen el trim, y los bits 15:8, el `HSICAL`, que no cambia.

### Preguntas para pensar

1. ¿Cada paso es de "unos 20 kHz", como dice el manual? ¿Son todos iguales?
2. El manual dice que con 16 el HSI queda en 8 MHz ±0,25 %. ¿Se cumple en tu chip, a temperatura ambiente?
3. El rango no es simétrico (de −4 % a +2,8 %). Si el trim se suma a `HSICAL = 110`, ¿qué te dice eso de la calibración de fábrica de tu chip?
4. ¿Por qué mover el trim de a un paso? ¿Y por qué descartar la ventana siguiente al cambio?
5. ¿Qué tiene de raro el trim 18? Fíjate también en el tamaño de los pasos 17→18 y 18→19.
6. Para el computador neuromórfico: con pasos de ~0,22 %, ¿con qué precisión podrías igualar el ritmo de dos nodos?

### Para comparar

`trim_ir_a()` (l. 142) y `e2_barrido()` (l. 325) en `claude/RelojHSI_CH32V203K8T/User/main.c`.

### Resultado (2026-10-04, `CLK_projects/CLK_CH32V203K8T_v4`)

| Trim | f_HSI | Error | | Trim | f_HSI | Error |
|---|---|---|---|---|---|---|
| 0 | 7 679 548 Hz | −4,01 % | | 18 | 8 000 000 Hz | **0,00 %** |
| 8 | 7 824 726 Hz | −2,19 % | | 24 | 8 111 616 Hz | +1,40 % |
| **16 (fábrica)** | 7 961 276 Hz | **−0,48 %** | | 31 | 8 230 724 Hz | +2,88 % |

- **Paso promedio: 17 779 Hz** (no "unos 20 kHz"). No es uniforme: va de 9 530 Hz (25→26) a 22 063 Hz (13→14). Los pasos chicos caen en los mismos lugares que en la tabla E2 de `claude/RelojHSI` (9→10 y 25→26), así que es una propiedad del chip, no ruido.
- **El trim 16 no cumple el "8 MHz ±0,25 %" del manual:** da −0,48 % a temperatura ambiente.
- **Toda la curva se corrió unos +700 ppm respecto de la E2 del 2026-10-02,** y en forma pareja (−4,08 → −4,01 %, −0,55 → −0,48 %, +2,80 → +2,88 %). La diferencia es un corrimiento global del HSI; no viene del método.
- **El trim 18 queda enganchado al cristal:** el barrido da exactamente 15 625 tics en 2 ventanas, y en el monitor 46 ventanas seguidas alternan 7813/7812 sin repetirse (23 s, deriva 0), igual que la prueba E2c de RelojHSI. Es el fenómeno del paso 6.
- La tabla completa está en la bitácora (2026-10-04, paso 4).

---

## Paso 5: el `BRR` de la UART

**Objetivo:** averiguar cuánto error de velocidad aguanta la UART antes de romperse. Es la pregunta práctica detrás del proyecto: si cada nodo usa su propio HSI, ¿cuánto pueden diferir sus relojes antes de que dejen de entenderse?

### La idea

```
HSI (trim 18, enganchado: 8 MHz exactos) → PLL ×12 → PCLK2 = 96 MHz → USART1: baudios = PCLK2 / BRR → PA9 ──► RX del WCH-LinkE ──► /dev/ttyACM0
                                                                       ▲                                        (recibe con SU propio reloj)
                                                         la perilla: BRR = 16 × USARTDIV
```

- La UART del CH32 transmite con un reloj; el receptor (el WCH-LinkE) recibe con otro. Si las velocidades difieren demasiado, los bits se muestrean fuera de lugar y llega basura.
- Con `HSITRIM` solo se alcanza de −4,01 % a +2,88 % (paso 4). Para buscar el límite hay que mover también el **`BRR`**: cada unidad lo cambia ≈ 0,12 % (1/833).
- Con el trim 18 el HSI queda enganchado al cristal (paso 4), así que la velocidad del transmisor se conoce con precisión: el único error es el que se agrega con el `BRR`.

### Lectura previa

| Fuente | Qué buscar |
|---|---|
| RM pág. 293 | Cap. 18 (USART): qué es una trama 8N1 |
| RM pág. 294–295 | §18.3: baudios = PCLK / (16 × USARTDIV), con USARTDIV = DIV_M + DIV_F/16; USART1 usa PCLK2. El ejemplo de 115 200 bps a 12 MHz, con 0,16 % de error. La tolerancia del receptor: la suma de los errores no debe pasar de ~3 % |
| RM pág. 303 | `USARTx_BRR`: DIV_Mantissa [15:4] y DIV_Fraction [3:0]. Como BRR = 16 × USARTDIV, queda **baudios = PCLK2 / BRR** |
| Esquema lógico, láminas 1 y 4 | PA9 → RX del WCH-LinkE; USART1 en el bus PB2 a 96 MHz |

### Proyecto

Crea `CLK_CH32V203K8T_v5` en `firmware/manual/CLK_projects/`. Parte del `v4`, que trae la regla (RTC más TIM1) y `trim_ir_a()`; el barrido de `HSITRIM` ya no hace falta.

> Hecho el 2026-10-04 en [`CLK_projects/CLK_CH32V203K8T_v5`](../CLK_projects/CLK_CH32V203K8T_v5/). A pedido del usuario, Claude escribió el código. El resultado está al final de este paso.

### 5a. Fijar la referencia

Lleva la perilla al trim 18, descarta la ventana del cambio y mide f_HSI con 4 ventanas. Con eso, la frecuencia real del bus es PCLK2 = 12 × f_HSI.

### 5b. Desajustar el `BRR`

- Desde el valor normal (`USART1->BRR` = 833), de a **1 unidad** hacia abajo (más rápido, error positivo) y hacia arriba (más lento, error negativo), hasta ±9 %.
- Para cada valor, en este orden:
  1. espera a que salga el último bit (`TC`);
  2. vuelve al `BRR` normal y anuncia, con texto legible, qué `BRR` y qué error vas a probar;
  3. espera `TC`, escribe el `BRR` desajustado y manda una **línea de prueba** conocida, por ejemplo `ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789`;
  4. espera `TC` y deja la línea en reposo unos ms antes de volver al `BRR` normal.
- Error de cada línea: `(PCLK2 real / BRR) / 115 200 − 1`.

### 5c. Leer el resultado en el PC

El CH32 solo transmite: no puede saber si la línea llegó bien. El límite se ve **en el PC**: en cada dirección, la última línea de prueba que llega intacta marca hasta dónde aguanta el receptor. Claude puede analizar la salida capturada con un script.

### Qué deberías ver

| | Valor de referencia |
|---|---|
| Líneas de prueba intactas | Desde un error negativo hasta uno positivo, sin huecos en el medio |
| Límites del receptor del WCH-LinkE | ≈ −4,8 % y ≈ +6,2 %: lo que midió `claude/RelojHSI` (E3b) con pasos de 2 unidades |
| Asimetría | Aguanta más hacia "más rápido" que hacia "más lento" |

### Preguntas para pensar

1. ¿Esto mide la tolerancia del CH32 o la del WCH-LinkE? ¿Cómo medirías la del CH32? (Pista: USART2 recibe por PA3.)
2. ¿Por qué con `HSITRIM` solo (paso 4) no alcanza para romper la UART?
3. Una trama 8N1 tiene 10 bits y el receptor muestrea cerca del centro de cada uno. ¿Cuánto error acumulado aguanta hasta el último bit? Compáralo con lo medido.
4. ¿Por qué el límite puede ser asimétrico?
5. El manual pide que la suma de errores no pase de ~3 %. Con dos nodos con HSI a −1,0 % y +1,6 % (de 0 a 70 °C, según el datasheet), ¿alcanza? ¿Y de −40 a 85 °C?
6. Para el computador neuromórfico: ¿conviene la UART entre nodos con HSI, un protocolo que lleve su propio reloj (SPI), o calibrar cada nodo con `HSITRIM`?

### Para comparar

`e3_uart()` (l. 507) y `e3b_brr()` (l. 552) en `claude/RelojHSI_CH32V203K8T/User/main.c`.

### Resultado (2026-10-04, `CLK_projects/CLK_CH32V203K8T_v5`)

- **Referencia:** con el trim 18, f_HSI = **8 000 000 Hz** (enganchado), así que PCLK2 = 96 000 000 Hz. El `BRR` normal de 833 (DIV_M = 52, DIV_F = 1) da 115 246 bps (+0,04 %).
- **150 pruebas**, de `BRR` = 764 a 915. El análisis se hizo en el PC con un script: para cada anuncio, se revisó si la línea siguiente llegó idéntica al patrón.

| Sentido | Última línea intacta | Primera línea rota |
|---|---|---|
| Transmisor más rápido | `BRR` = 785 → **+6,16 %** | `BRR` = 784 → +6,29 % |
| Transmisor más lento | `BRR` = 876 → **−4,87 %** | `BRR` = 877 → −4,98 % |

- **El receptor del WCH-LinkE aguanta de −4,87 % a +6,16 %**, con resolución de ~0,12 %. El corte es limpio: después de la primera línea rota no llega ninguna intacta. Coincide con lo que midió `claude/RelojHSI` (E3b: −4,77 a +6,15 %, con pasos de 2).
- **Lo primero que se rompe es el bit 7,** el último bit de datos: `D` (0x44) llega como `Ä` (0xC4). Cuando el transmisor va más **rápido**, se rompen letras y dígitos. Cuando va más **lento**, solo se rompen las letras: los dígitos `0`–`9` (bit 6 = 0) siguen llegando bien.
- 💡 **Interpretación:** el centro de la ventana está en +0,65 %, no en 0. Puede ser que el receptor del Link muestree un poco después del centro de cada bit, o que su propio reloj esté corrido. No se comprobó.

---

## Paso 6: HSE encendido y apagado

**Objetivo:** comprobar si el cristal, cuando oscila, "tira" del HSI que está en el mismo chip, y si en el trim 18 lo **engancha en fase**. Es el hallazgo del paso 11 de la guía de conceptos, repetido con tus propios proyectos.

### La idea

```
6a  regla = LSI (no depende del cristal)     HSE apagado → encendido → apagado     ¿cambia el HSI?
6b  regla = HSE (el cristal)                 64 ventanas en los trims 17, 18 y 19  ¿se corre la fase?
6c  regla = HSE                              MCO = HSI en PA8: no → sí → no        ¿la salida MCO cambia el HSI?
```

- **6a:** para ver si el cristal cambia al HSI no se puede usar el cristal como regla. El **LSI** (RC interno de ~40 kHz) es impreciso, pero no depende del HSE. Su deriva lenta se cancela midiendo **apagado–encendido–apagado** y comparando el del medio con el promedio de los extremos.
- **6b:** si el HSI está enganchado al cristal, en 64 ventanas (32 s) el RTC cuenta **exactamente** lo esperado y las ventanas alternan 7812/7813 sin repetirse. Si corre libre, el desvío crece con el tiempo.
- **6c (extra):** `claude/RelojHSI` midió ~700 ppm menos que los pasos 2 a 4 y tenía MCO = HSI activo en PA8. Esta parte comprueba si eso influye.

### Lectura previa

| Fuente | Qué buscar |
|---|---|
| RM pág. 56 | `RCC_RSTSCKR`: `LSION` (bit 0) y `LSIRDY` (bit 1). `RCC_BDCTLR.RTCSEL` = 10 para el LSI, y la nota de que la fuente no se puede cambiar sin un `BDRST` |
| Datasheet pág. 47 | El LSI: de 25 a 60 kHz |
| RM pág. 39 y 43 | MCO por PA8 en modo alternativo; `MCO[3:0]` = 0101 para el HSI; ciclos truncados al cambiar |
| Guía de conceptos, paso 11 | E2b y E2c de `claude/RelojHSI`: lo que se encontró el 2026-10-02 |
| Esquema lógico, láminas 3 y 7 | El multiplexor `RTCSEL` con la entrada del LSI, y el dominio de respaldo |

### Proyecto

Crea `CLK_CH32V203K8T_v6` en `firmware/manual/CLK_projects/`. Parte del `v5`, que trae la regla, `trim_ir_a()` y `ppm_de()`. El `rtc_init()` tiene que aceptar la fuente (`RCC_RTCCLKSource_LSI` o `RCC_RTCCLKSource_HSE_Div128`); para el LSI, `RCC_LSICmd(ENABLE)` y esperar `RCC_FLAG_LSIRDY`.

> Hecho el 2026-10-04 en [`CLK_projects/CLK_CH32V203K8T_v6`](../CLK_projects/CLK_CH32V203K8T_v6/). A pedido del usuario, Claude escribió el código. El resultado está al final de este paso.

### 6a. ¿El cristal cambia al HSI? (regla = LSI)

- `rtc_init(LSI)` y después TIM1. Para cada trim de 15 a 21:
  1. HSE apagado: descartar una ventana y sumar 8 (`a`);
  2. HSE encendido, esperando `HSERDY`: igual (`b`);
  3. HSE apagado otra vez: igual (`c`).
- Corrimiento del HSI con el HSE encendido = (a + c − 2b) / 2b. Si es positivo, el HSI se aceleró: con el HSI más rápido, la ventana dura menos y el LSI cuenta menos.

### 6b. Prueba de fase (regla = HSE)

- `rtc_init(HSE)`: hace otro `BDRST` y cambia `RTCSEL`. Descarta 2 ventanas.
- Para los trims 17, 18 y 19: descarta una ventana, cuenta el total de 64 ventanas (esperado: 64 × 7812,5 = **500 000**) y cuántas veces dos ventanas seguidas dan el mismo valor.

### 6c. Extra: la salida MCO

Con el trim 16 y la regla HSE: MCO apagado, encendido (`RCC_MCOConfig(RCC_MCO_HSI)`, con PA8 en modo alternativo push-pull) y apagado otra vez, 8 ventanas cada uno. El corrimiento se calcula igual que en 6a.

### Qué deberías ver

| | Referencia (`claude/RelojHSI`, 2026-10-02) |
|---|---|
| 6a: HSI con el HSE encendido | Se acelera de +300 a +950 ppm en casi todos los trims (el trim 19, ~0) |
| 6b: trim 18 | Desvío de 0 tics y 0 ventanas repetidas: **enganchado** |
| 6b: trims 17 y 19 | Corren libres: miles de ppm de desvío |
| 6c | Sin referencia: es una prueba nueva |

Dura unos 3,5 minutos y la salida aparece por partes.

### Preguntas para pensar

1. ¿Por qué el LSI sirve de regla aunque sea impreciso (de 25 a 60 kHz)? ¿Qué cancela la medición apagado–encendido–apagado?
2. ¿Por qué hace falta un `BDRST` para pasar el RTC del LSI al HSE?
3. Con el HSE encendido, ¿cuánto se acelera el HSI? ¿Es igual en todos los trims?
4. En el paso 4, el trim 18 alternó 7813/7812 sin repetirse durante 23 s (desvío 0). En el 6b quedó a −7 tics y 9 ventanas repetidas en 32 s, mucho más cerca de 8 MHz que el 17 y el 19, pero sin desvío 0. ¿Qué diferencia hay entre estar **enganchado** y estar solo **"tironeado"** hacia la frecuencia del cristal (*pulling*)?
5. ¿Por qué medir el HSI con el cristal encendido no da la frecuencia que tendría un nodo sin cristal?
6. Para el computador neuromórfico: si dos osciladores cercanos se enganchan solos, ¿qué podría pasar con dos CH32 conectados (E4)? ¿Es bueno o malo para una red sin reloj global?
7. (6c) ¿La salida MCO cambia la frecuencia del HSI? ¿Explica los ~700 ppm de diferencia con RelojHSI?

### Para comparar

`e2b_enganche()` (l. 413) y `e2c_fase()` (l. 456) en `claude/RelojHSI_CH32V203K8T/User/main.c`.

### Resultado (2026-10-04, `CLK_projects/CLK_CH32V203K8T_v6`)

**6a: regla = LSI** (`RCC_BDCTLR = 0x00008200`, `RTCSEL = 2`; ~150 000 tics de LSI en 4 s, o sea un LSI de ~37 kHz):

| Trim | 15 | 16 | 17 | 18 | 19 | 20 | 21 |
|---|---|---|---|---|---|---|---|
| HSI con el HSE encendido | +651 | +889 | +841 | +234 | +194 | +500 | +451 ppm |

Con el cristal oscilando, el HSI se **acelera en todos los trims**, igual que en la E2b de `claude/RelojHSI` (+300 a +950 ppm). Los trims 18 y 19 se aceleran menos.

**6b: prueba de fase, regla = HSE** (64 ventanas = 32 s, esperado 500 000 tics):

| Trim | Total | Desvío | f_HSI − 8 MHz | Ventanas repetidas |
|---|---|---|---|---|
| 17 | 501 146 | +1146 tics | −0,23 % | 23 |
| **18** | **499 993** | **−7 tics** | **+14 ppm** | **9** |
| 19 | 498 786 | −1214 tics | +0,24 % | 26 |

- Los trims 17 y 19 corren libres.
- El trim 18 quedó a +14 ppm, ~150 veces más cerca de 8 MHz que sus vecinos, pero **sin enganche completo**: la fase se corrió 7 tics en 32 s y hubo 9 ventanas repetidas. En el paso 4, minutos antes, estuvo enganchado durante 23 s sin desvío.
- 💡 **Interpretación:** interpolando entre los trims 17 y 19, el trim 18 "libre" estaría cerca de +74 ppm, en el **borde del rango de enganche**. A veces se engancha del todo, y otras queda solo "tironeado" hacia la frecuencia del cristal (*pulling*). No está comprobado.

**6c: salida MCO** (trim 16, regla = HSE): con MCO = HSI en PA8, el HSI cambia **+7 ppm**, por debajo de la resolución (~16 ppm en 8 ventanas). **La salida MCO no explica los ~700 ppm** de diferencia con `claude/RelojHSI`. Con esto quedan descartados el método (paso 3) y el MCO; lo que queda es un corrimiento del HSI entre días, por temperatura o alimentación, sin comprobar.

---

## Mis notas

Espacio para tus predicciones y valores medidos. **Las respuestas a las preguntas para pensar van en [`../CLK_projects/README.md`](../CLK_projects/README.md)**, donde están todas juntas, paso por paso.

### Paso 1
- Predicción (1a):
- Medido (1a):
- Medido (1b):
- Respuestas:

### Paso 2
- Predicción:
- Medido:
- Respuestas:

### Paso 3
- Predicción:
- Medido:
- Respuestas:

### Paso 4
- Predicción:
- Medido:
- Respuestas:

### Paso 5
- Predicción:
- Medido:
- Respuestas:

### Paso 6
- Predicción:
- Medido:
- Respuestas:
