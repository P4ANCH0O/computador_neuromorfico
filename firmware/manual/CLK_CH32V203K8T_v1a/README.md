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
| [1](#paso-1-la-fuente-del-reloj-del-sistema) | Fuente del reloj del sistema: HSE → HSI | `SWS=2`, `PLLSRC=0`, `HSITRIM=16`, `HSICAL` | ⏳ 1a ✅ 2026-10-03 · 1b ✅ 2026-10-04 (`CLK_CH32V203K8T_v1b`) · 1c: traza ✅ (`CLK_CH32V203K8T_v1c`), falta el depurador |
| [2](#paso-2-la-regla-el-rtc-contando-el-cristal) | La regla: el RTC contando el cristal | ~15 700 tics por `Delay_Ms(1000)` | ✅ 2026-10-04 (`CLK_projects/CLK_CH32V203K8T_v2`): 15 698–15 704 tics, −0,48 %; control: 15 625 exactos |
| [3](#paso-3-ventana-precisa-con-tim1) | Ventana de 500 ms con TIM1 | ~7856 tics por ventana → f_HSI | ⬜ |
| [4](#paso-4-hsitrim) | `HSITRIM` de 0 a 31 | Una tabla como la de E2 | ⬜ |
| [5](#paso-5-el-brr-de-la-uart) | `BRR` de la UART | Dónde se rompe la UART | ⬜ |
| [6](#paso-6-hse-encendido-y-apagado) | HSE encendido/apagado, con el LSI como regla | El enganche HSI↔HSE | ⬜ |

Los pasos 1 y 2 están detallados. Los pasos 3 a 6 están en versión resumida, y Claude los detalla con el mismo formato cuando llegues a cada uno.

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

**Objetivo:** reemplazar `Delay_Ms` por una ventana de tiempo exacta (según el HSI) y calcular f_HSI.

**Lectura previa:** capítulo 14 (timer avanzado TIM1, pág. 211); `TIMx_PSC` y `TIMx_ATRLR` (pág. 238).

**Qué hacer:** configurar TIM1 con un tic de 100 µs (prescaler = PCLK2 / 10 000 − 1) y una ventana de 5000 tics (500 ms). En la interrupción de *update*, leer cuánto avanzó el RTC desde la ventana anterior. Fíjate en cómo `User/ch32v20x_it.c` declara las interrupciones: WCH usa un atributo propio.

**Qué deberías ver:** unos 7856 tics por ventana con el trim de fábrica (7812,5 si el HSI fuera exacto). Con eso, f_HSI = 8 MHz × 7812,5 / tics.

**Preguntas:**
- ¿Por qué el auto-reload es N − 1 y no N? El ejemplo oficial de WCH usa N y queda con 100 ppm de error.
- ¿Por qué conviene descartar la primera ventana?
- ¿Cuál es la resolución de una ventana? (1 tic en 7812 ≈ ±128 ppm)

**Para comparar:** `tim1_ventana_init()`, `TIM1_UP_IRQHandler`, `hsi_hz()`.

---

## Paso 4: `HSITRIM`

**Objetivo:** mover la perilla de ajuste fino del HSI y medir su curva.

**Lectura previa:** `RCC_CTLR`, campo `HSITRIM` (págs. 41–42).

**Qué hacer:** con `RCC_AdjustHSICalibrationValue()`, barrer `HSITRIM` de 0 a 31 **de a un paso**, para que el PLL siga el cambio. Descarta la primera ventana después de cada cambio, guarda los resultados en una tabla e imprímela al final.

**Qué deberías ver:** una tabla como la de E2: trim 0 ≈ −4,08 %, trim 16 ≈ −0,55 %, trim 31 ≈ +2,80 %. El paso promedio es de ~17,7 kHz y no es uniforme. Y algo raro en el trim 18.

**Preguntas:**
- ¿Por qué el trim 18 da 8 000 000 Hz exactos? La respuesta está en el paso 6.
- Si el paso promedio es de 17,7 kHz, ¿por qué el manual dice "unos 20 kHz"?

**Para comparar:** `trim_ir_a()`, `e2_barrido()`.

---

## Paso 5: el `BRR` de la UART

**Objetivo:** encontrar cuánto error de reloj tolera la UART antes de romperse.

**Lectura previa:** capítulo 18 (USART, pág. 293); generador de baudios y tolerancia (págs. 294–295: el manual garantiza al menos 3 %); `USARTx_BRR` (pág. 303).

**Qué hacer:** imprimir una línea de prueba con el `BRR` desajustado de a poco, hacia arriba y hacia abajo, hasta que el texto llegue corrupto.

**Qué deberías ver:** el receptor del WCH-LinkE tolera de −4,77 % a +6,15 %.

**Preguntas:**
- ¿Esto mide la tolerancia del CH32 o la del WCH-LinkE?
- ¿Por qué con `HSITRIM` solo no alcanza para romper la UART?

**Para comparar:** `e3_uart()`, `e3b_brr()`.

---

## Paso 6: HSE encendido y apagado

**Objetivo:** ver si el cristal "tira" del HSI cuando sus frecuencias están cerca (enganche).

**Lectura previa:** `RCC_RSTSCKR` (`LSION`/`LSIRDY`, pág. 56); `RTCSEL` = LSI (pág. 55); [paso 11 de la guía de conceptos](../../../docs/conceptos/relojes-hsi-hse.md).

**Qué hacer:** usar el LSI como regla del RTC, que no depende del HSE, y medir el HSI con el HSE apagado, encendido y apagado otra vez. Después, una prueba de fase de 64 s contra el HSE en los trims 17, 18 y 19.

**Qué deberías ver:** con el HSE encendido, el HSI se acelera entre +300 y +950 ppm. En el trim 18 queda enganchado: 1 000 000 tics exactos en 64 s.

**Preguntas:**
- ¿Por qué medir el HSI con el HSE encendido da un resultado sesgado?
- ¿Qué tiene que ver esto con las redes de osciladores acoplados del paso 8.3 de la guía de conceptos?

**Para comparar:** `e2b_enganche()`, `e2c_fase()`.

---

## Mis notas

Espacio para tus predicciones, valores medidos y respuestas a las preguntas.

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
