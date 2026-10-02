# Relojes del CH32V203: oscilador interno (HSI) vs externo (HSE)

Esta guía explica paso a paso cómo funciona el reloj del CH32V203K8T6, desde la física del oscilador hasta los registros, y por qué conviene usar el reloj **interno** en un computador neuromórfico hecho con varios MCUs.

**Fuentes:** manual de referencia CH32FV2x_V3xRM V2.5 [R14] y datasheet CH32V203DS0 V2.8 [R15]. Las páginas son las del **visor PDF** (en el papel impreso son 5 menos). Copias locales: `docs/CH32FV2x_V3xRM-V2.5-EN.pdf` [L10] y `docs/CH32V203DS0-V2.8-EN.pdf` [L11].

**Convención de esta guía:**
- 📘 **dice el fabricante:** dato tomado del manual o del datasheet, con su cita.
- 🧠 **principio general:** física o electrónica general que WCH no documenta para este chip.
- 💡 **interpretación:** razonamiento propio aplicado al proyecto, sin verificar.

---

## Paso 0: tres palabras que hay que separar

| Palabra | Qué es | Ejemplo en el CH32V203 |
|---|---|---|
| **Oscilador** | Circuito que genera una señal periódica por sí solo | HSI (RC interno de 8 MHz), HSE (amplificador interno + cristal externo) |
| **Reloj** | Señal cuadrada que marca el ritmo de los flip-flops; cada flanco es un "tic" | SYSCLK, HCLK, PCLK1, PCLK2 |
| **Protocolo** | Reglas para que **dos** dispositivos intercambien datos | UART, SPI, I2C, pulsos o *spikes* |

El reloj interno **no tiene protocolo**: es un oscilador que solo sirve dentro del chip y no se comunica con nada. Lo que sí tiene es un **procedimiento de control** (encenderlo, esperar a que se estabilice, calibrarlo y seleccionarlo), que se explica en el paso 5. Comunicarse "usando el reloj interno" significa elegir un protocolo que funcione **aunque cada MCU tenga su propio reloj, distinto del de los demás**. Ese es el paso 8.

---

## Paso 1: ¿tenemos oscilador interno? **Sí, dos.**

📘 El CH32V203 tiene **cuatro** fuentes de reloj posibles [R15, pág. 11; R14, pág. 33]:

| Fuente | Tipo | Frecuencia | ¿Está en nuestro K8T6 (LQFP32)? | Para qué sirve |
|---|---|---|---|---|
| **HSI** | RC **interno** | 8 MHz, calibrado de fábrica | ✅ siempre | Reloj del sistema por defecto |
| **LSI** | RC **interno** | ~40 kHz (25 a 60 kHz) | ✅ siempre | Watchdog independiente (IWDG), RTC, despertar |
| **HSE** | Cristal o reloj **externo** | 3 a 25 MHz | ✅ cristal Y1 de la placa (8 MHz, ver nota) | Reloj del sistema más preciso |
| **LSE** | Cristal **externo** | 32,768 kHz | ❌ el LQFP32 no tiene los pines OSC32_IN/OUT ni VBAT [R15, pág. 23] | RTC preciso |

Nota sobre el cristal Y1: el `system_ch32v20x.c` de tus proyectos asume `HSE_VALUE = 8 MHz` (`ch32v20x.h`, línea 36) y configura `PLL = HSE × 12 = 96 MHz`. Como el `printf` a 115200 baudios funcionó y `SystemCoreClockUpdate()` (que lee los registros) informó 96 000 000 Hz (bitácora del 2026-09-26), deducimos que la placa tiene un cristal de 8 MHz que oscila bien. ‹por confirmar› la marca impresa sobre Y1.

---

## Paso 2: cómo funciona por dentro un oscilador RC (HSI)

🧠 **Principio general.** WCH no publica el circuito interno del HSI. Lo que sigue es el funcionamiento típico de un **oscilador de relajación RC**:

```
        ┌──── R (o fuente de corriente) ────┐
 VDD ───┤                                    ├── nodo V_C ──┬── C ── GND
        └────────────────────────────────────┘              │
                                                  comparador: ¿V_C > umbral?
                                                     │ sí → descarga C, conmuta la salida
                                                     ▼
                                               salida cuadrada ≈ 8 MHz
```

1. El condensador `C` se carga a través de `R`.
2. Cuando la tensión cruza un umbral, un comparador lo descarga y conmuta la salida.
3. El ciclo se repite. El período es proporcional a `R·C` (y depende también del umbral y del retardo del comparador).

El problema es que `R` y `C` están fabricados en el propio silicio:
- **Proceso de fabricación:** cada chip sale con un `R·C` distinto.
- **Temperatura:** la resistencia del silicio varía con la temperatura.
- **Tensión de alimentación:** los umbrales y las corrientes dependen de VDD.

📘 Por eso WCH aplica dos correcciones [R14, pág. 36 y 42]:

| Mecanismo | Registro | Quién lo fija | Detalle |
|---|---|---|---|
| **Calibración de fábrica** | `RCC_CTLR.HSICAL[7:0]` (bits 15:8, solo lectura) | WCH, chip por chip | Se carga automáticamente después de cada reset |
| **Ajuste del usuario** | `RCC_CTLR.HSITRIM[4:0]` (bits 7:3, lectura y escritura) | Tu programa | Se **suma** a HSICAL. Por defecto vale 16 (el centro). Cada paso equivale a **unos 20 kHz** (≈0,25 % de 8 MHz) |

💡 Como HSITRIM tiene 5 bits (0 a 31) y parte en 16, se puede mover unos −16 o +15 pasos, es decir, aproximadamente **−4 % a +3,7 %**. Esto es una extrapolación del dato "unos 20 kHz por paso": la curva real hay que medirla (experimento E2).

📘 **Resultado final**, según la tabla 4-13 [R15, pág. 47]:

| Parámetro | Mín. | Típ. | Máx. |
|---|---|---|---|
| Frecuencia (calibrada) | | 8 MHz | |
| **Precisión, de 0 a 70 °C** | **−1,0 %** | | **+1,6 %** |
| **Precisión, de −40 a 85 °C** | **−2,2 %** | | **+2,2 %** |
| Ciclo de trabajo | 45 % | 50 % | 55 % |
| **Tiempo de arranque** | | | **8 µs** |
| Consumo | 120 µA | 180 µA | 270 µA |

📘 El LSI es mucho peor: de 25 a 60 kHz, con 39 kHz como valor típico [R15, pág. 47]. Es decir, puede desviarse −36 % o +54 % del valor nominal de 40 kHz.

---

## Paso 3: cómo funciona un cristal (HSE)

🧠 **Principio general.** Un cristal de cuarzo es una lámina que **vibra mecánicamente** (efecto piezoeléctrico): al aplicarle tensión se deforma, y al deformarse genera tensión. Su frecuencia de resonancia depende del **corte y del tamaño de la lámina**, no de una `R·C` del silicio. Además, tiene un factor de calidad Q altísimo: solo "acepta" oscilar en una banda muy estrecha. Por eso un cristal comercial típico se especifica en **decenas de ppm** (partes por millón). La tolerancia exacta del Y1 depende de su modelo, que está ‹por confirmar›.

El MCU solo aporta el **amplificador** (un oscilador tipo Pierce: un inversor con una resistencia de realimentación). Los dos condensadores externos de carga completan el circuito:

```
        OSC_IN (PD0) ──┬──[ cristal 8 MHz ]──┬── OSC_OUT (PD1)
                       │                     │
                      CL1                   CL2      (≈ 20 pF, según el cristal)
                       │                     │
                      GND                   GND
   (dentro del chip: inversor + RF ≈ 250 kΩ entre OSC_IN y OSC_OUT)
```

📘 Datos del HSE [R15, pág. 46; R14, pág. 36]:

| Parámetro | Valor |
|---|---|
| Rango del cristal | 3 a 25 MHz (8 MHz típico) |
| Resistencia de realimentación RF | 250 kΩ |
| Carga recomendada | 20 pF (con RS = 60 Ω) |
| Corriente de excitación | 0,53 mA (a 3,3 V con 20 pF de carga) |
| **Tiempo de arranque** | **2,5 ms** (cristal de 8 MHz) |

¿Por qué tarda tanto en arrancar? 🧠 La vibración mecánica parte del ruido y crece de a poco, ciclo a ciclo, hasta estabilizarse. Por eso existe el bit `HSERDY`: el hardware no entrega el reloj hasta que la oscilación es estable [R14, pág. 36].

📘 **Modo bypass:** también se puede inyectar un **reloj externo** ya formado en OSC_IN (hasta 25 MHz) y dejar OSC_OUT libre. Se configura con `HSEBYP = 1` antes de poner `HSEON = 1` [R14, pág. 36 y 42]. La señal debe superar 0,8·VIO en alto y quedar bajo 0,2·VIO en bajo [R15, pág. 45]. Esto es importante para el paso 9.

---

## Paso 4: HSI vs HSE, cara a cara

| | **HSI (interno)** | **HSE (cristal)** | Fuente |
|---|---|---|---|
| Precisión | ±1–2,2 % = **10 000 a 22 000 ppm** | ~decenas de ppm 🧠 | [R15, pág. 47] |
| Arranque | **≤ 8 µs** | **2,5 ms** (~300 veces más lento) | [R15, pág. 46–47] |
| Consumo del oscilador | 180 µA típ. | 0,53 mA de excitación | [R15, pág. 46–47] |
| Componentes externos | ninguno | cristal + 2 condensadores | [R14, pág. 36] |
| Pines usados | ninguno | PD0/PD1 (quedan libres como GPIO si no se usa HSE) | [R14, pág. 135–136] |
| ¿Puede fallar? | no depende de nada externo | sí (cristal roto, soldadura, ruido) → existe el CSS | [R14, pág. 39–40] |
| Después de un reset | **siempre arranca con HSI** | hay que encenderlo por software | [R14, pág. 38] |
| Al despertar de Stop/Standby | **el hardware vuelve a HSI** | queda apagado (`HSEON` se borra) | [R14, pág. 33 y 42] |

**¿Qué significa un 1 % en la práctica?** 1 % = 10 000 ppm. Un reloj con un error del 1 % se adelanta o atrasa **10 ms por segundo**, es decir, 36 s por hora. Con un cristal de 20 ppm, el error es de 20 µs por segundo.

**Y entre dos MCUs**, el número que importa es el error **relativo**. El caso peor entre 0 y 70 °C es un chip a −1,0 % y otro a +1,6 %:

```
1,016 / 0,990 = 1,026  →  2,6 % de diferencia entre los dos relojes
```

Entre −40 y 85 °C, la diferencia puede llegar a ~4,5 % (1,022 / 0,978). Así, si el MCU A envía un pulso de "1000 µs" según su reloj, el MCU B puede medir **entre 974 y 1026 µs** según el suyo (de 0 a 70 °C).

---

## Paso 5: el "protocolo" interno, o cómo se enciende y se elige un reloj

### 5.1 El árbol de reloj del CH32V203K8T6 (familia D6) [R14, pág. 33]

```
HSI (RC, 8 MHz)  ──┬────────────────────────────────────────────►  SW=00 ┐
                   └─► ÷2 o ÷1 (HSIPRE) ──┐                              │
                                          ├► PLLSRC ► PLL ×2…×18 ► SW=10 ├─► SYSCLK (≤144 MHz)
HSE (Y1, 8 MHz)  ──┬─► ÷1 o ÷2 (PLLXTPRE) ┘           (PLLMUL)           │
                   └────────────────────────────────────────────►  SW=01 ┘

SYSCLK ─► HPRE (÷1…÷512) ─► HCLK ─┬─► CPU, DMA, SRAM
                                  ├─► ÷8 ─► SysTick
                                  ├─► PPRE1 ─► PCLK1 (TIM2–4, USART2…)
                                  └─► PPRE2 ─► PCLK2 (TIM1, USART1, GPIO, ADC…)

MCO (PA8) ◄─ MCO[3:0] = SYSCLK | HSI | HSE | PLLCLK/2
LSI (RC, ~40 kHz) ─► IWDG, RTC
```

### 5.2 Qué pasa desde que conectas la placa hasta `main()`

Este es el código real de tu proyecto `firmware/manual/EXTI_CH32V203K8T/` [L12]:

1. **Reset (POR):** 📘 el hardware deja `HSION = 1` y `HSIRDY = 1`, y `SW = 00`, o sea, **la CPU arranca corriendo a 8 MHz desde el HSI** [R14, pág. 42 y 46]. `HSICAL` se carga con el valor de fábrica.
2. **`Startup/startup_ch32v20x_D6.S`:** configura la pila, las interrupciones y `mtvec`, y luego ejecuta `jal SystemInit` (línea 249). Todo esto corre sobre el HSI.
3. **`SystemInit()`** (`User/system_ch32v20x.c`): asegura `HSION = 1`, deja `SW` en HSI, apaga HSE, CSS y PLL, limpia los flags de interrupción y llama a `SetSysClock()`.
4. **`SetSysClockTo96_HSE()`**, porque tu archivo tiene `#define SYSCLK_FREQ_96MHz_HSE` en la línea 25:
   1. `HSEON = 1` → espera `HSERDY` con un **tiempo límite** (`HSE_STARTUP_TIMEOUT = 0x1000` iteraciones).
   2. Prescalers: HCLK = SYSCLK, PCLK2 = HCLK, PCLK1 = HCLK/2.
   3. Con el PLL **apagado** 📘 (sus parámetros solo se pueden escribir así [R14, pág. 37]): `PLLSRC = HSE`, `PLLXTPRE = ÷1`, `PLLMUL = ×12` → 8 × 12 = 96 MHz.
   4. `PLLON = 1` → espera `PLLRDY` (bloqueo ≤ 200 µs [R15, pág. 48]).
   5. `SW = 10` (PLL) → espera a que `SWS = 10`. 📘 "El cambio de fuente ocurre solo si la fuente destino está lista" [R14, pág. 38].
5. **`main()`** corre a 96 MHz, con una precisión de cristal.

⚠️ **Detalle importante:** si el cristal no arranca, el `else` de `SetSysClockTo96_HSE()` **no hace nada** (solo trae un comentario). El chip sigue a 8 MHz en HSI, aunque la variable `SystemCoreClock` diga 96 000 000 hasta que llames a `SystemCoreClockUpdate()`. Por eso tu `main()` imprime `SystemClk:`: si algún día ves `8000000`, el HSE falló.

### 5.3 Los registros clave

| Registro | Bits | Uso |
|---|---|---|
| `RCC_CTLR` (0x40021000) | `HSION`, `HSIRDY`, `HSITRIM[4:0]`, `HSICAL[7:0]`, `HSEON`, `HSERDY`, `HSEBYP`, `CSSON`, `PLLON`, `PLLRDY` | Encender, calibrar y verificar los osciladores [R14, pág. 41–42] |
| `RCC_CFGR0` (0x40021004) | `SW`, `SWS`, `HPRE`, `PPRE1/2`, `PLLSRC`, `PLLXTPRE`, `PLLMUL`, `MCO[3:0]` | Elegir la fuente, los divisores, el PLL y la salida MCO [R14, pág. 43–46] |
| `RCC_INTR` (0x40021008) | `HSIRDYIE`, `CSSF`, `CSSC`… | Interrupciones de "listo" y de falla del HSE [R14, pág. 46–48] |
| `EXTEN_CTR` (0x40023800) | `HSIPRE` (bit 4) | Elige si entra HSI o HSI/2 al PLL [R14, pág. 618–619] |

### 5.4 El PLL no arregla la imprecisión

🧠 El PLL **multiplica la frecuencia, y con ella el error relativo, que se mantiene igual**. Si el HSI está a 8 MHz + 1,6 %, el PLL ×12 entrega 96 MHz + 1,6 %. Además, el PLL puede añadir jitter propio, que el datasheet no especifica. Por eso `SYSCLK_FREQ_96MHz_HSI` (que existe comentada en tu `system_ch32v20x.c`, línea 32) te da la misma velocidad de CPU, pero con la precisión del HSI.

### 5.5 Seguridad: el CSS (Clock Security System)

📘 Con `CSSON = 1`, si el HSE falla mientras se usa, el hardware **apaga el HSE y el PLL, vuelve al HSI** y genera una NMI (`CSSF`) [R14, pág. 39–40]. El HSI es la red de seguridad: por eso WCH recomienda **no apagarlo nunca** [R14, pág. 36]. (Hay chips en los que el CSS no funciona: los CH32V20x_D6 con el quinto dígito del lote, contado desde el final, igual a 0 [R14, pág. 42].)

---

## Paso 6: qué periféricos sienten el error del reloj

Todo lo que mide el tiempo **hereda el error relativo** de SYSCLK:

| Periférico | Efecto con HSI (±1–2,2 %) |
|---|---|
| `Delay_Ms()` / SysTick | Un `Delay_Ms(1000)` dura entre ~978 y ~1022 ms |
| Timers (PWM, input capture) | Miden el tiempo con "su propia regla", que tiene un error de ±% |
| **UART** | 📘 La tolerancia total del receptor (suma de los errores de las dos puntas, de la cuantización del BRR y del canal) **no es menor a 3 %** [R14, pág. 295]. Dos nodos con HSI: 2,6 % en el peor caso de 0 a 70 °C → **funciona, pero muy al límite**; con ~4,5 % (de −40 a 85 °C) → puede fallar |
| USB | 🧠 USB full-speed exige ±0,25 % (especificación USB 2.0) → el HSI **no alcanza**; hace falta HSE |
| SPI / I2C | **No importa**: el reloj viaja junto con los datos, en el cable SCK/SCL |

💡 **Conclusión clave:** con reloj interno, los protocolos **síncronos** (que llevan su propio reloj) y los basados en **eventos** funcionan siempre. Los **asíncronos de tiempo fijo** (UART) funcionan al límite. Los que codifican información en la **duración** de un intervalo pierden resolución en proporción al error relativo.

---

## Paso 7: bajo consumo, o por qué el HSI gana en un sistema dirigido por eventos

📘 En el modo **Stop**, HSE, HSI y PLL se detienen. Se despierta con **cualquier interrupción externa (EXTI)**, y al despertar **el sistema corre con HSI** [R14, pág. 24–25]:

| Despertar desde | Tiempo, con HSI [R15, pág. 48] |
|---|---|
| Sleep | 1,44 µs |
| Stop (regulador en modo normal) | **22,87 µs** |
| Stop (regulador en bajo consumo) | 75,53 µs |
| Standby | 4,82 ms (equivale a un reset) |

Si después de despertar quisieras volver al HSE, tendrías que esperar los ~2,5 ms de arranque del cristal más ≤ 200 µs de bloqueo del PLL, unas **100 veces más** que el despertar con HSI.

---

## Paso 8: por qué el reloj **interno** encaja con un computador neuromórfico

💡 **Interpretación propia.** Confirma con quien propuso la idea qué tenía en mente exactamente.

### 8.1 El cerebro no tiene un reloj global

🧠 Una red neuronal biológica no tiene un "cristal" que sincronice todas las neuronas: cada una tiene su propia dinámica y se comunica con **eventos** (*spikes*). La información está en **qué** neurona disparó, **cuándo** y **con qué frecuencia**. Los computadores neuromórficos grandes copian esto. Por ejemplo, SpiNNaker es un sistema **GALS** (*Globally Asynchronous, Locally Synchronous*): los procesadores viven en "islas" síncronas, cada una con su reloj, y las islas se comunican por una red asíncrona de paquetes de eventos [R17, por revisar].

Tu red de CH32V203 con HSI es exactamente un sistema GALS:
- **Localmente síncrono:** dentro de cada MCU, todo marcha al ritmo de su HSI (→ PLL → 96 MHz).
- **Globalmente asíncrono:** entre MCUs no hay un reloj común. Cada uno tiene su propia frecuencia, que difiere en algunos % de la de los demás y que deriva con la temperatura.

Si en cambio todos compartieran un reloj externo (paso 9), tendrías un **computador síncrono clásico** repartido en varios chips, que es justo lo que la arquitectura neuromórfica busca evitar.

### 8.2 Las cuatro razones concretas

| # | Razón | Fundamento |
|---|---|---|
| 1 | **Independencia (GALS):** cada nodo es una "neurona" con su propio tiempo, sin cable de reloj compartido que distribuir ni sincronizar | §8.1 |
| 2 | **Dirigido por eventos y de bajo consumo:** un nodo puede dormir en Stop hasta que llegue un *spike* por EXTI y despertar en ~23 µs **ya corriendo con HSI** (lo fuerza el hardware). Con HSE perdería ~2,7 ms en cada despertar | 📘 [R14, pág. 25; R15, pág. 46–48] |
| 3 | **Escala y costo:** N nodos sin N cristales. Además, PD0/PD1 quedan libres como GPIO en el K8T6 | 📘 [R14, pág. 135–136] |
| 4 | **Robustez:** el HSI no depende de componentes externos y es la red de seguridad del chip | 📘 [R14, pág. 36 y 39–40] |

### 8.3 "Abusar" del reloj interno: la imprecisión como recurso

💡 Aquí está la parte interesante. Las "debilidades" del HSI se pueden **aprovechar**:

1. **Heterogeneidad natural:** dos neuronas biológicas nunca son idénticas, y dos HSI tampoco: cada chip trae su propio `HSICAL` de fábrica. Una red de MCUs tiene, sin hacer nada, nodos con ritmos intrínsecos levemente distintos.
2. **`HSITRIM` como perilla de software:** permite cambiar la frecuencia del reloj de un nodo en pasos de ~0,25 % mientras el programa corre. Se puede usar para:
   - darle a cada nodo una frecuencia intrínseca distinta;
   - **sincronizar nodos por *spikes***, como las luciérnagas: cada nodo corrige su fase o su `HSITRIM` cuando recibe un pulso de sus vecinos. Este es el modelo de osciladores acoplados por pulsos de Mirollo y Strogatz [R18, por revisar], emparentado con las redes neuronales oscilatorias. 📘 El CH32V203 no tiene hardware de sincronización automática del HSI (el manual no lo describe), así que habría que hacerlo por software.
3. **El desfase entre relojes como fuente de aleatoriedad:** 🧠 las neuronas estocásticas necesitan ruido. Dos osciladores independientes (por ejemplo HSI y LSI) derivan uno respecto del otro de forma impredecible, una técnica conocida para generar números aleatorios. 📘 El CH32V203 no tiene periférico RNG (según el resumen de la familia [R14, pág. 3], el RNG está en los V30x).
4. **El tiempo como canal de información (codificación temporal):** el intervalo entre *spikes* codifica un valor. El error relativo entre los relojes (≤ 2,6 % de 0 a 70 °C) fija la **resolución** de ese código. O se diseña un código tolerante (por ejemplo, contar *spikes* o comparar intervalos *relativos* del mismo emisor), o se **calibra**: el receptor mide un tren de referencia y corrige.

---

## Paso 9: el caso contrario, compartir el reloj con MCO

📘 La salida **MCO** (`RCC_CFGR0.MCO[3:0]`) puede sacar **SYSCLK, HSI, HSE o PLLCLK/2** por **PA8**, configurado como salida alternativa push-pull [R14, pág. 39 y 43; R15, pág. 25]. En tu placa, PA8 está en el header P1. El manual advierte que puede haber ciclos truncados al arrancar o al cambiar de fuente [R14, pág. 43].

💡 Si conectas el PA8 de un MCU "maestro" (con MCO = HSI) al OSC_IN de otro MCU configurado en **HSE bypass**, los dos quedan con **el mismo reloj** (síncronos), aunque ninguno tenga cristal. Ojo: el esclavo igual arranca con su propio HSI hasta que cambia de fuente. Esto sirve como **experimento de control**: comparar la misma red de *spikes* en modo síncrono (reloj compartido) y asíncrono (HSI propio en cada nodo).

---

## Paso 10: experimentos para entenderlo midiendo (proyectos `manual/`, los escribes tú)

Ordenados del más simple al más complejo. Ninguno está probado todavía.

### E1: leer la calibración de tu chip
Lee `RCC->CTLR` e imprime `HSICAL` (bits 15:8), `HSITRIM` (bits 7:3) y `RCC->CFGR0` `SWS` (bits 3:2).
**Predicción:** `HSITRIM = 16`, `SWS = 2` (PLL) y un `HSICAL` propio de tu chip. Si algún día tienes un segundo chip, compara los dos `HSICAL`.

### E2: medir el HSI contra el cristal (un solo MCU)
- **Idea:** la CPU corre con HSE (precisión de cristal) y "mira" al HSI desde afuera.
- **Montaje:** MCO = HSI en **PA8** → jumper a **PA0** (`TIM2_ETR`, [R15, pág. 23]). Hay que mover el jumper del LED1.
- **Medición:** TIM2 en **modo de reloj externo 2** (cuenta los flancos de ETR) [R14, pág. 247]. Con una ventana de 5 ms (cronometrada por SysTick, que viene del cristal), debería contar ~40 000 flancos. Cabe en los 16 bits del timer y da una resolución de 1/40 000 ≈ 25 ppm. Revisa en la misma sección el divisor `ETPS` y el filtro `ETF` del ETR, por si hace falta dividir la entrada.
- **Barrido:** recorre `HSITRIM` de 0 a 31 e imprime la frecuencia de cada paso. Así obtienes **tu propia curva** y verificas el "~20 kHz por paso".
- **Extra:** calienta el chip con el dedo o con aire tibio y observa cómo deriva.

### E3: medir la tolerancia real de la UART
- **Configuración:** compila con `SYSCLK_FREQ_96MHz_HSI`. El MCU envía `printf` al WCH-LinkE, que es la referencia (se supone precisa, ‹por confirmar›).
- **Procedimiento:** sube `HSITRIM` paso a paso desde 16 e imprime `trim=N` en cada paso. La **última línea legible** en `picocom` marca el límite. Repite bajando.
- **Resultado:** con la curva de E2 lo traduces a % y lo comparas con el "≥ 3 %" del manual.

### E4: dos nodos, primer *spike* (cuando haya una segunda placa)
- **Montaje:** el nodo A emite pulsos por un GPIO cada T ms según su HSI. El nodo B los recibe por **EXTI** (lo que ya practicas en `EXTI_CH32V203K8T`) y mide el intervalo con un timer según **su** HSI.
- **Lo que mide:** la diferencia entre T y lo medido **es el error relativo entre los dos relojes**.
- **Siguiente paso:** corregirlo con `HSITRIM` y lograr una sincronización tipo luciérnaga. Ahí está la "comunicación abusando del reloj interno".

---

## Resumen en una tabla

| Pregunta | Respuesta corta |
|---|---|
| ¿Hay oscilador interno? | Sí: **HSI** de 8 MHz (RC calibrado de fábrica) y **LSI** de ~40 kHz. El chip **siempre arranca** con el HSI |
| ¿Qué tan preciso es? | −1,0/+1,6 % de 0 a 70 °C; ±2,2 % de −40 a 85 °C. Un cristal es ~1000 veces mejor |
| ¿Se puede ajustar? | Sí: `HSITRIM` (5 bits, ~20 kHz o ~0,25 % por paso), en tiempo de ejecución |
| ¿Tiene protocolo? | No. Tiene un procedimiento de control (ON → RDY → PLL → SW → SWS). La comunicación la define el protocolo que elijas |
| ¿Por qué el interno en un sistema neuromórfico? | Nodos independientes (GALS, sin reloj global), despertar rápido por eventos (~23 µs vs ~2,7 ms), sin cristales que escalar, y la heterogeneidad y la deriva se pueden aprovechar como recurso |
| ¿Cuál es el costo? | Los protocolos de tiempo fijo (UART) quedan al límite, USB no funciona y los códigos temporales pierden resolución en proporción al desfase entre relojes |
