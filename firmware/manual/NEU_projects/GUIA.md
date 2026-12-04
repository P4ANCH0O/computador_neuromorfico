# NEU_projects: guía de estudio de las neuronas y los *spikes*

Proyecto **manual**: el código lo escribes tú. La meta del tema es llegar a **dos CH32V203K8T6, cada uno con su propio reloj HSI, comunicándose por *spikes* como dos neuronas**. Es el experimento E4 que quedó pendiente en el estudio del reloj. Se llega en 6 etapas: tres con una placa (el *spike*, medir el tiempo y la neurona) y tres con dos placas.

- **Por qué así:** [docs/conceptos/relojes-hsi-hse.md](../../../docs/conceptos/relojes-hsi-hse.md), paso 8 (red sin reloj global, GALS) y paso 10 (E4).
- **Lo que ya sabes del reloj:** la guía del CLK, [`../CLK_CH32V203K8T_v1a/README.md`](../CLK_CH32V203K8T_v1a/README.md). Esta guía usa su método de medición (paso 3) y sus hallazgos (pasos 4 y 6).
- **Manual de referencia (RM):** `docs/CH32FV2x_V3xRM-V2.5-EN.pdf`. **Datasheet (DS):** `docs/CH32V203DS0-V2.8-EN.pdf`. Las páginas que cita esta guía son **las del visor PDF**.
- **Ejemplos oficiales de WCH (EVT):** `~/Downloads/CH32V20xEVT/EVT/EXAM/`. Míralos **después** de escribir tu versión, no antes.
- **Versión de referencia de Claude:** a pedido del usuario (2026-10-06), Claude escribe primero su versión de cada etapa en [`firmware/claude/NEU_projects/`](../../claude/NEU_projects/README.md), con el mismo nombre (`NEU_CH32V203K8T_v<etapa>`) y el nombre interno terminado en `_claude`. Igual que con los EVT: mírala **después** de escribir la tuya.
- **Preguntas para pensar:** se responden en [`README.md`](README.md), en esta misma carpeta.
- **Para imprimir:** [`Recopilatorio_relojes_CH32V203K8T6.pdf`](Recopilatorio_relojes_CH32V203K8T6.pdf), en esta misma carpeta. Son 30 páginas, entre el esquemático de la placa, el datasheet, el manual y las láminas del proyecto, con lo justo para dibujar a mano el circuito de los relojes (HSI, HSE, LSI y LSE).
- **Glosario:** [`Glosario_siglas_CH32V203K8T6.pdf`](Glosario_siglas_CH32V203K8T6.pdf), con el significado de cada sigla, registro y bit (SW, SWS, PLLMUL, HSIPRE, CC1S…), dónde está y su fuente.
- **Simulación de la neurona:** [`firmware/claude/NEU_projects/sim_lif.py`](../../claude/NEU_projects/sim_lif.py). De ahí salen los valores esperados de las etapas 3, 5 y 6. Puedes cambiarle los parámetros para predecir.

> Si MRS2 muestra caracteres raros en este archivo, es porque abre los archivos como GBK. Léelo en GitHub o en otro editor.

---

## Cómo estudiar cada etapa

El mismo ciclo del CLK: **leer** las páginas indicadas → **predecir** en papel → **escribir** el código (tú) → **compilar y flashear** → **verificar** con la tabla *Qué deberías ver* → **comparar** con el ejemplo de WCH → **responder** las preguntas en `README.md` → **revisar con Claude**.

### Cómo crear cada versión

- Con el asistente *New Project* de MRS2: chip CH32V203K8T6, *Location* en `firmware/manual/NEU_projects/` y nombre `NEU_CH32V203K8T_v<etapa>` (`_v1`, `_v2`…). Si una etapa tiene partes que conviene guardar por separado, agrégale la letra (`_v3a`, `_v3b`).
- Copia el código de la versión anterior. Las versiones cerradas no se modifican.
- Pídele a Claude el `Makefile`. Si compilas o flasheas con `make`, termina con `make clean`. Con las dos placas conectadas, elige cuál flashear con `make flash LINK=<serie del WCH-LinkE>` (ver *Para las etapas 4 a 6*).
- **Desde la etapa 1, el reloj del sistema va desde el HSI**, como en el `CLK_CH32V203K8T_v1b`: en `User/system_ch32v20x.c`, comenta la línea 25 (`SYSCLK_FREQ_96MHz_HSE`) y descomenta la 32 (`SYSCLK_FREQ_96MHz_HSI`). La red tiene que funcionar sin cristal, y con el cristal oscilando el HSI se acelera (CLK, paso 6).

### Herramientas

Las mismas del CLK (F7/F8 o `make`/`make flash`, y el monitor serie de MRS2 o `picocom`). Para depurar desde la terminal: `docs/instalacion/linux.md` §10. **Cuidado:** si una sesión de depuración se corta con el programa corriendo, puede quedar un breakpoint escrito en la flash. Se revisa con `compare-sections .text` y se arregla volviendo a flashear (CLK, paso 1c).

---

## Hardware

### Pines de esta guía

| Pin | Pin del LQFP32 | Header | Uso | Por qué este |
|---|---|---|---|---|
| **PA5** | 11 | P1 | **Salida** del *spike* (el "axón") | Libre. No compite con la UART ni con el SWD |
| **PA6** | 12 | P1 | **Entrada** del *spike* (la "dendrita"): EXTI6 y TIM3_CH1 | Su función alternativa por defecto es `TIM3_CH1` [DS, pág. 24; RM, pág. 136]: la misma señal sirve para la interrupción y para la captura por hardware |
| PA4 | 10 | P1 | Generador de *spikes* de prueba (etapa 3b) | Libre |
| PA0 | 6 | P1 | Opcional: LED1 con un jumper, para ver los disparos | Ya tiene el jumper del blink |

**No uses** PA9/PA10 (USART1, el `printf`), PA13/PA14 (SWD, el WCH-LinkE) ni PD0/PD1 (el cristal).

PA5 y PA6 están **lado a lado** en el header P1 (fila `PA5 | PA6`, ver `docs/hardware.md`): un solo jumper hembra–hembra hace el lazo de las etapas 1 y 2.

### Para las etapas 4 a 6 (dos placas)

- **Segunda placa** CH32V203K8T6, igual a la primera.
- **GND común** entre las dos placas, siempre. Nunca unas los 3V3 de dos fuentes distintas.
- **El cable del *spike*:** PA5 de una placa → PA6 de la otra, con un **resistor de 1 kΩ en serie**. 💡 Si por un error de programa los dos pines quedan como salida en niveles opuestos, el resistor limita la corriente a ~3,3 mA.
- **Alimentación de la placa B:** por su USB-C (P7) o por un segundo WCH-LinkE.
- **Programar:** con un solo WCH-LinkE alcanza: se cambia el cable SWD (SWDIO, SWCLK, GND) de una placa a la otra.
- **Montaje actual (2026-10-06): dos WCH-LinkE**, uno por placa. La placa A (la del CLK) está en el Link `6A578F06EFF4` y la B en el `77568F06FCF3`; cada uno da su propio puerto serie (`docs/hardware.md`, *Dos placas*). Se flashea con `make flash LINK=<serie>` (`docs/instalacion/linux.md` §13).
- **Ver las dos salidas serie a la vez:** hace falta un segundo WCH-LinkE o un adaptador USB-serie (CH340 o CP2102) conectado al PA9 de la segunda placa. En las etapas 4 y 5 alcanza con ver la placa B, que es la que mide.

---

## Mapa de etapas

| Etapa | Placas | Qué se hace | Qué se debería ver | Estado |
|---|---|---|---|---|
| [1](#etapa-1-el-spike-salida-por-pa5-entrada-por-pa6-con-exti) | 1 | Emitir un *spike* por PA5 y recibirlo por PA6 con EXTI | Recibidos = emitidos | ⏳ `claude/NEU_projects/NEU_CH32V203K8T_v1_comentado` (código escrito y comentado por Claude a pedido del usuario; estaba en `manual/` y se movió el 2026-12-04, porque `manual/` es solo para código del usuario): **1a ✅ 2026-10-06** en la placa A con el jumper PA5 → PA6 (recibidos = emitidos, de 1 a 14); 1c sin jumper ✅ (recibidos = 0). Faltan 1b y el resto de 1c |
| [2](#etapa-2-medir-el-tiempo-entre-spikes-con-la-captura-de-tim3) | 1 | Medir el intervalo entre *spikes* (ISI) con la captura de entrada de TIM3 | 10 000 tics exactos (el mismo reloj se mide a sí mismo) | ⬜ |
| [3](#etapa-3-una-neurona-lif) | 1 | Una neurona LIF que integra *spikes* y dispara | ISI de 16 tics con `I = 100`; nunca dispara con `I = 60` | ⬜ |
| [4](#etapa-4-e4a-el-reloj-de-la-otra-placa) | 2 | E4a: B mide los *spikes* de A con su propio reloj | La diferencia entre los dos HSI, en ppm | ⬜ |
| [5](#etapa-5-e4b-sinapsis-a--b) | 2 | E4b: la neurona A excita a la neurona B | B dispara cada n *spikes* de A, según el peso | ⬜ |
| [6](#etapa-6-e4c-acoplamiento-mutuo-y-sincronización) | 2 | E4c: A ↔ B. ¿Se sincronizan? | Sin acoplamiento la fase se corre; con acoplamiento se fija | ⬜ |

---

## Etapa 1: el *spike*, salida por PA5, entrada por PA6 con EXTI

**Objetivo:** emitir un pulso corto por PA5 y detectarlo por PA6 con una interrupción externa (EXTI), en la misma placa. Es la base de todo lo demás: un *spike* es un evento sin datos, y lo único que importa es que llegó y cuándo.

### La idea

```
main(): cada 1 s ─► PA5 = 1, Delay_Us(ancho), PA5 = 0         (el "axón")
                     │ jumper PA5 → PA6
                     ▼
PA6 (entrada con pull-down) → AFIO_EXTICR2: EXTI6 = puerto A → EXTI: flanco de subida → PFIC: EXTI9_5 (n.º 39)
                                                                                          │
                                          EXTI9_5_IRQHandler(): recibidos++ y borra el flag
```

### Lectura previa

| Pág. | Qué buscar |
|---|---|
| RM **130** | §10.2.3: la línea EXTI *n* solo puede venir del pin *n* de algún puerto. ¿Qué línea le toca a PA6? §10.2.4: entradas de funciones alternativas, con pull opcional |
| RM **131** | §10.2.6 y 10.2.7: configuración de entrada y de salida. ¿Qué pasa con el driver de salida en modo entrada? |
| RM **145–146** | `GPIOx_CFGLR`: `MODE` y `CNF` de PA5 (salida push-pull) y de PA6 (entrada con pull) |
| RM **147** | `GPIOx_OUTDR`: en modo entrada con pull, este bit elige pull-up (1) o pull-down (0). `GPIOx_BSHR`: sube o baja un bit sin tocar los demás |
| RM **156** | `AFIO_EXTICR2`: el campo `EXTI6[3:0]` (0000 = puerto A) |
| RM **53** | `RCC_APB2PCENR`: `IOPAEN` y `AFIOEN`. El ejemplo EXTI0 de WCH enciende los dos: ¿para qué hace falta el de AFIO? |
| RM **99–100** | §9.4: diagrama de EXTI y los cuatro pasos para usar una interrupción externa |
| RM **101–103** | `EXTI_INTENR`, `EXTI_RTENR`, `EXTI_FTENR` y `EXTI_INTFR`. El flag se borra **escribiendo un 1** |
| RM **88–89** | Tabla 9-2, vectores del CH32V20x_D6: `EXTI9_5` es la n.º 39. ¿Por qué PA6 no tiene una interrupción propia? |
| DS **24** | Tabla 3-1-1: PA5 (pin 11) y PA6 (pin 12, `TIM3_CH1`) |

### 1a. Emitir y contar

1. **Relojes:** GPIOA y AFIO, con `RCC_APB2PeriphClockCmd`.
2. **Pines:** PA5 como `GPIO_Mode_Out_PP` y PA6 como `GPIO_Mode_IPD` (entrada con pull-down).
3. **EXTI:** `GPIO_EXTILineConfig(GPIO_PortSourceGPIOA, GPIO_PinSource6)` y `EXTI_Init` con `EXTI_Line6`, `EXTI_Mode_Interrupt` y `EXTI_Trigger_Rising`.
4. **PFIC:** `NVIC_Init` con `EXTI9_5_IRQn`.
5. **El manejador:** declara `void EXTI9_5_IRQHandler(void) __attribute__((interrupt("WCH-Interrupt-fast")));`. El nombre tiene que ser **exacto**: es el que está en la tabla de vectores del arranque (`Startup/startup_ch32v20x_D6.S`, l. 64). Adentro: revisa `EXTI_GetITStatus(EXTI_Line6)`, suma 1 a un contador `recibidos` y borra el flag con `EXTI_ClearITPendingBit(EXTI_Line6)`.
6. **`main()`:** cada 1 s, un *spike* (`GPIO_SetBits`, `Delay_Us(10)`, `GPIO_ResetBits`), suma 1 a `emitidos` e imprime los dos contadores.

Antes de flashear, **predice** qué vas a ver.

### 1b. La perilla del ancho del pulso

Cambia el ancho: 100 µs, 10 µs, 1 µs y, por último, sin `Delay_Us` (`GPIO_SetBits` seguido de `GPIO_ResetBits`). ¿Cuál es el pulso más corto que EXTI todavía detecta? El manual no lo dice: hay que medirlo.

### 1c. La perilla de la entrada

1. Quita el jumper, con PA6 en pull-down. ¿Llega algo?
2. Sin jumper, con PA6 **flotante** (`GPIO_Mode_IN_FLOATING`): toca el pin con el dedo. ¿Aparecen *spikes* que nadie emitió?
3. Con el jumper, cambia a `EXTI_Trigger_Rising_Falling`. ¿Cuántos recibidos cuenta por cada *spike*?

### Qué deberías ver

| Caso | Esperado |
|---|---|
| 1a | `recibidos` = `emitidos`, siempre |
| 1b con 100 µs y 10 µs | `recibidos` = `emitidos` |
| 1b, el pulso más corto | ‹por medir› |
| 1c sin jumper, con pull-down | `recibidos` no avanza |
| 1c sin jumper, flotante | Puede contar *spikes* falsos al tocar el pin. Depende del ruido |
| 1c, los dos flancos | `recibidos` = 2 × `emitidos` |

### Opcional: con el depurador

Pon un breakpoint dentro de `EXTI9_5_IRQHandler` y mira `EXTI_INTFR` en el panel Watch: `*(unsigned*)0x40010414` [RM, pág. 101]. El bit 6 debería estar en 1 al entrar y en 0 después de borrarlo. Cuidado: mientras la CPU está detenida, `main()` no emite.

### Preguntas para pensar

1. ¿Por qué el contador `recibidos` tiene que ser `volatile`? ¿Qué podría hacer el compilador si no lo es?
2. ¿Qué pasa si no borras el flag en el manejador? ¿Y si escribes mal el nombre del manejador? (Pista: en el arranque, todos los manejadores que no defines caen en el mismo lazo infinito, l. 146–201. Es el lazo donde quedó el chip en el CLK 1c.)
3. `EXTI9_5` atiende las líneas 5 a 9. Si llegaran *spikes* por PA6 y por PA7, ¿cómo sabrías cuál fue?
4. Pull-down o flotante: ¿qué representa un cable suelto en una red de neuronas, y qué debería "oír" la neurona?
5. ¿Cuánto tarda desde el flanco hasta que entra el manejador? ¿Cómo lo medirías? (Se responde en la etapa 2.)
6. Si el receptor solo **cuenta** *spikes*, ¿qué información se pierde?

### Para comparar

EVT `EXTI/EXTI0/User/main.c` (`EXTI0_INT_INIT`: PA0, pull-up, flanco de bajada) y `EXTI/EXTI0/User/ch32v20x_it.c` (el manejador: la declaración en la l. 16 y el cuerpo en la l. 54). Tu proyecto `manual/EXTI_CH32V203K8T` puede servir de calentamiento: reproduce ahí el ejemplo EXTI0 tal cual antes de empezar.

La versión de Claude: `firmware/claude/NEU_projects/NEU_CH32V203K8T_v1/User/main.c`. Las tres perillas de 1b y 1c son `#define` (l. 40–43); el manejador está en la l. 64, la configuración en `spike_init()` (l. 81), y `imprimir_config()` (l. 135) muestra, campo por campo, los registros de GPIO, AFIO y EXTI que quedaron configurados.

---

## Etapa 2: medir el tiempo entre *spikes* con la captura de TIM3

**Objetivo:** que el **hardware** anote el instante de cada *spike*. TIM3 captura su contador en cada flanco de PA6 (`TIM3_CH1`). En modo **PWM input**, además, el contador se reinicia con cada *spike*, así que el registro de captura da **directamente el intervalo entre *spikes*** (ISI).

### La idea

```
HSI → PLL ×12 → HCLK 96 MHz → PCLK1 = 48 MHz (PPRE1 ÷2) → ×2 → reloj de TIM2 y TIM3 = 96 MHz   [RM, pág. 33]

TIM2: PSC ÷ 9600 → 10 kHz → ATRLR = 999 → update cada 100 ms → interrupción: spike de 100 µs por PA5
                                                                    │ jumper PA5 → PA6
TIM3: PSC ÷ 960 → 100 kHz (tic de 10 µs) ◄── PA6 = TIM3_CH1
      flanco de subida: CH1CVR ← CNT y CNT = 0 (modo reset) → ISI en tics
      flanco de bajada: CH2CVR ← CNT                         → ancho del pulso en tics
```

### Lectura previa

| Pág. | Qué buscar |
|---|---|
| RM **33** | Figura 3-3: "if (PB1 prescaler = 1) ×1, else ×2" hacia TIM2–7. En el CLK 1c viste `PPRE1 = ÷2`. ¿A cuánto cuenta TIM3? |
| RM **54–55** | `RCC_APB1PCENR`: `TIM2EN` y `TIM3EN` |
| RM **133** | Tabla 10-2: la captura de entrada usa el pin como entrada flotante |
| RM **136** | Tabla 10-17: `TIM3_CH1` → PA6 con `TIM3_RM = 00` (sin remapeo) |
| RM **249** | §15.3.1, captura de entrada: los seis pasos. **Ojo con la trampa de `CC1S`** (abajo) |
| RM **250** | §15.3.4, modo PWM input: dos canales con polaridades opuestas y `SMS` en modo reset |
| RM **258–259** | `TIMx_SMCFGR`: `TS = 101` (TI1FP1) y `SMS = 100` (reset) |
| RM **260–262** | `TIMx_DMAINTENR` (`CC1IE`) y `TIMx_INTFR` (`CC1IF`, `CC1OF`) |
| RM **263–266** | `TIMx_CHCTLR1`: `CC1S`, `IC1PSC` e `IC1F` (el filtro) |
| RM **267–268** | `TIMx_CCER`: `CC1P` (polaridad) y `CC1E` (habilita la captura) |
| RM **269–270** | `TIMx_PSC`, `TIMx_ATRLR`, `TIMx_CH1CVR` y `TIMx_CH2CVR` |
| RM **89** | Tabla 9-2: TIM2 es la n.º 44 y TIM3 la n.º 45 |

**Trampa:** la pág. 249 dice que, para tomar TI1 como entrada de IC1, `CC1S` va en `10b`. Pero la pág. 250 y la descripción del registro (pág. 266) dicen `01b` = "IC1 mapped on TI1", y la biblioteca de WCH usa `TIM_ICSelection_DirectTI = 0x0001` (`Peripheral/inc/ch32v20x_tim.h`, l. 281). Usa la biblioteca.

### 2a. Experimento de control: el reloj se mide a sí mismo

1. **El generador:** TIM2 con interrupción de *update* cada 100 ms (como el TIM1 del CLK v3, pero con `TIM2_IRQn` y `TIM2_IRQHandler`). En la interrupción, un *spike* de 100 µs por PA5.
2. **La captura:** TIM3 con `PSC = 960 − 1`, `ATRLR = 0xFFFF`, canal 1 con `TIM_PWMIConfig` (subida en CH1, bajada en CH2), `TIM_SelectInputTrigger(TIM3, TIM_TS_TI1FP1)` y `TIM_SelectSlaveMode(TIM3, TIM_SlaveMode_Reset)`. Interrupción `CC1` con `TIM3_IRQn`.
3. En `TIM3_IRQHandler`, guarda `TIM_GetCapture1` (ISI) y `TIM_GetCapture2` (ancho) en variables `volatile` y levanta una bandera. **Imprime en `main()`**, no en la interrupción.
4. Puedes dejar la EXTI de la etapa 1 funcionando en paralelo: la captura y la interrupción leen el mismo pin.

**Predice:** ¿cuántos tics de 10 µs hay en 100 ms? ¿Y si el HSI va a −0,48 %?

### 2b. La perilla de la resolución

Cambia el `PSC` de TIM3 a `96 − 1` (tics de 1 µs). Ahora 100 ms son 100 000 tics, y un contador de 16 bits llega hasta 65 535. **Predice** qué número aparece en `CH1CVR` y por qué. Después piensa cómo medir intervalos largos sin perder resolución.

### 2c. La latencia de la interrupción (la pregunta 1.5)

Con `PSC = 0` en TIM3 (tics de ~10 ns), lee `TIM3->CNT` al **entrar** a `EXTI9_5_IRQHandler`. Como el flanco de subida reinició el contador, ese valor es el tiempo desde el flanco hasta tu código, en ciclos de 96 MHz. Los ISI largos desbordan el contador, pero eso no afecta a esta lectura, que se hace justo después del flanco.

### Qué deberías ver

| Caso | Esperado |
|---|---|
| 2a, ISI | **10 000 tics**, sin variar (o ±1 si coincide con el borde de un tic). Emisor y receptor usan el **mismo** HSI, así que su error se cancela |
| 2a, ancho | ~10 tics (100 µs), un poco más por el tiempo de entrar a la interrupción |
| 2b | **34 464** (100 000 − 65 536) en lugar de 100 000 |
| 2c | ‹por medir›: algunas decenas o centenas de ciclos |

### Opcional: con el depurador

Mira `TIM3_CNT` y `TIM3_CH1CVR` en el panel Watch: `*(unsigned short*)0x40000424` y `*(unsigned short*)0x40000434` [RM, pág. 253]. Detén la CPU y vuelve a mirar: ¿el contador sigue corriendo? (RM, pág. 252, §15.3.10: depende del módulo DBG.)

### Preguntas para pensar

1. ¿Por qué el control de 2a tiene que dar exacto, aunque el HSI vaya a −0,48 %? ¿Qué cambia cuando el emisor está en otra placa?
2. Rango y resolución: con tics de 10 µs, ¿cuál es el ISI más largo que puedes medir? ¿Y la resolución relativa en un ISI de 100 ms? ¿Cómo medirías ISI de varios segundos sin perder resolución? (Pista: la interrupción de *update* de TIM3.)
3. ¿Por qué es peor leer `TIM3->CNT` dentro del manejador de EXTI que usar la captura por hardware? ¿Qué le agrega al instante medido?
4. La pág. 249 dice `CC1S = 10b`, y las págs. 250 y 266 dicen `01b`. ¿Cómo decides cuál vale?
5. ¿Qué pasa con `CC1OF` si llegan dos *spikes* antes de que leas `CH1CVR`? ¿Qué significa eso para una neurona que recibe ráfagas?
6. ¿Para qué sirve el filtro `IC1F`? ¿Qué pasaría con un cable largo y ruidoso entre dos placas?

### Para comparar

EVT `TIM/Input_Capture/User/main.c` (la misma idea con TIM1 en PA8: `Input_Capture_Init`, l. 36, con `TIM_PWMIConfig` y modo reset) y su `ch32v20x_it.c` (`TIM1_CC_IRQHandler`, l. 54; ese ejemplo imprime dentro de la interrupción, justo lo que conviene evitar) y `TIM1_UP_IRQHandler` en `CLK_projects/CLK_CH32V203K8T_v3/User/main.c` (l. 61–72), para la interrupción del generador.

---

## Etapa 3: una neurona LIF

**Objetivo:** programar una neurona *leaky integrate-and-fire* (LIF). Integra los *spikes* que llegan por PA6, pierde carga con el tiempo (la fuga) y dispara por PA5 al pasar un umbral.

### El modelo

En tiempo continuo [R22, §1.3, ecs. 1.5, 1.12 y 1.13]:

- τ_m · du/dt = −(u − u_rest) + R·I(t): el potencial *u* tiende a *u_rest* con la constante de tiempo τ_m, y la corriente *I* lo empuja hacia arriba;
- si *u* llega al umbral θ: *spike*, y *u* vuelve a *u_r*.

En el chip, con un tic de Δt = 1 ms, **enteros** (el núcleo no tiene unidad de punto flotante: OpenOCD lee `misa = 0x40901105`, sin las letras F ni D), `u_rest = u_r = 0`, y en este orden:

1. **fuga:** `u -= u >> k` (con k = 4, τ ≈ 15,5 tics);
2. **entradas:** `u += I`, más `w` por cada *spike* recibido desde el tic anterior (los cuenta la EXTI de la etapa 1);
3. **disparo:** si `u >= θ` (θ = 1000), un *spike* por PA5 y `u = 0`.

El tic lo da TIM2 con una interrupción cada 1 ms (`PSC = 9600 − 1`, `ATRLR = 9`). El cálculo va dentro de esa interrupción.

### Lectura previa

| Fuente | Qué buscar |
|---|---|
| R22, §1.3 | Las ecuaciones 1.5 y 1.6: la solución sin entrada es una exponencial que decae con τ_m |
| La etapa 2 | Para medir el ISI de la neurona con la captura, si haces el lazo PA5 → PA6 |
| `sim_lif.py` | Las mismas cuentas en Python. Úsalo para predecir |

### 3a. Corriente constante, sin cables

Con `w = 0` y una corriente `I` constante, la neurona dispara sola y de forma periódica. Imprime el ISI en tics cada vez que dispara. Además, guarda los primeros 200 valores de `u` en un arreglo y después imprímelos (una traza, como la del CLK 1c: a 115 200 baudios no alcanza a imprimir un valor por milisegundo).

**Predice** con lápiz: sin disparos, `u` se estabiliza donde la fuga iguala a la entrada, `u∞ ≈ I · 2^k`. ¿Desde qué `I` dispara?

### 3b. Entradas por *spikes*: la integración temporal

Con `I = 0`, usa PA4 como generador: dentro del mismo tic, cada M tics saca un pulso por PA4. Pon un jumper de PA4 a PA6. Con `w = 300`, prueba M = 2, 3, 4, 5, 6 y 8.

### 3c. Opcional: la curva f–I y el período refractario

Barre `I` de 60 a 400 e imprime la frecuencia de disparo. Después agrega un período refractario de *r* tics (después de disparar, la neurona ignora todo durante *r* tics). ¿Cuál es la frecuencia máxima?

Para ver los disparos a simple vista con el LED de PA0, alarga el pulso (por ejemplo, 20 ms encendido) y usa una neurona más lenta (k = 7, τ ≈ 128 tics).

### Qué deberías ver

Con k = 4 y θ = 1000 (según `sim_lif.py`):

| 3a: `I` | 60 | 62 | 63 | 64 | 70 | 100 | 200 | 400 |
|---|---|---|---|---|---|---|---|---|
| ISI (tics) | nunca dispara | nunca dispara | 66 | 54 | 34 | 16 | 6 | 3 |

| 3b: una entrada cada M tics (`w = 300`) | 2 | 3 | 4 | 5 | 6 | 8 |
|---|---|---|---|---|---|---|
| Entradas por cada disparo | 4 | 5 | 6 | 8 | nunca | nunca |

La reobase está entre `I = 62` y `I = 63` (θ / 2^k = 62,5). En 3b, la misma cantidad de *spikes* hace disparar o no según qué tan juntos lleguen.

### Opcional: con el depurador

Pon `u` en el panel Watch y avanza tic por tic con un breakpoint en la interrupción de TIM2. Mientras la CPU está detenida, TIM2 sigue contando: al seguir, ¿se acumulan interrupciones?

### Preguntas para pensar

1. ¿Por qué `u -= u >> k` es una fuga exponencial? ¿Qué τ da k = 4 con tics de 1 ms?
2. La reobase: ¿por qué con `I = 60` nunca dispara, aunque cada tic sume 60?
3. En 3b, los mismos *spikes* hacen disparar o no según qué tan juntos lleguen. ¿Qué "calcula", entonces, la neurona?
4. ¿Por qué la neurona avanza con un tic fijo y no solo cuando llega un *spike*? ¿Cómo sería la versión dirigida por eventos, usando la solución exacta exp(−Δt/τ) de la ec. 1.6?
5. Si el HSI de esta placa va 0,5 % más lento, ¿cambia el comportamiento de la neurona? ¿Y visto desde otra placa?
6. Con enteros, `u >> 4` vale 0 cuando `u < 16`. ¿Qué efecto tiene eso sobre la fuga? ¿Cómo lo evitarías?

### Para comparar

No hay ejemplo de WCH. Compara tus números con `sim_lif.py`, y tu interrupción del tic con el TIM1 del CLK v3.

---

## Etapa 4: E4a, el reloj de la otra placa

**Objetivo:** medir, desde la placa B, qué tan rápido corre el reloj de la placa A. A emite un *spike* cada 500 ms según **su** HSI, y B mide el intervalo con su TIM3 según **su** HSI. La diferencia es el error relativo entre los dos relojes.

### La idea

```
Placa A (emisor)                                        Placa B (receptor)
HSI_A → TIM2: spike cada 500 ms ─ PA5 ──[1 kΩ]──► PA6 → TIM3_CH1: ISI en tics de 10 µs de B ─ printf ─► WCH-LinkE
GND ──────────────────────────────────────────────── GND
```

- **A:** la etapa 2 sin la captura, con TIM2 en `PSC = 9600 − 1` y `ATRLR = 4999` (500 ms).
- **B:** la etapa 2 sin el generador, con TIM3 en `PSC = 960 − 1`. 500 ms son 50 000 tics, dentro de los 16 bits.
- Las dos placas con el reloj del sistema desde el **HSI** y el cristal apagado.
- Para usar un solo proyecto en las dos placas, elige el papel con un `#define` (A o B) y compila dos veces. 💡 También se puede elegir con un jumper: un pin libre a GND significa "soy B".

### Lectura previa

| Fuente | Qué buscar |
|---|---|
| Guía del CLK, paso 3 | El método de la ventana y por qué el ARR es N − 1 |
| Guía del CLK, paso 6, y conceptos, paso 11 | El HSE encendido acelera al HSI +194…+889 ppm |
| DS **47** | Tabla 4-13: precisión del HSI (−1,0/+1,6 % de 0 a 70 °C). ¿Cuánto podrían diferir dos placas en el peor caso? |

### 4a. Predecir

Flashea el `CLK_projects/CLK_CH32V203K8T_v3` en cada placa y anota el error de su HSI: ε_A y ε_B. B debería contar unos 50 000 × (1 + ε_B − ε_A) tics.

> **Medido el 2026-10-06** (Claude, con los dos Links): ε_A = **−0,60 %** (placa A, `HSICAL` = 110); en la placa B (`HSICAL` = 190), el v3 da **8 000 000 Hz exactos**, con ventanas 7813/7812 alternadas sin repetirse. Ojo con ese valor antes de usarlo como ε_B (pregunta 2).

### 4b. Medir

B suma 64 intervalos y muestra el desvío en ppm respecto de 64 × 50 000. Un tic en 50 000 son 20 ppm; la suma de 64 baja a ~0,3 ppm.

### 4c. La perilla remota

Cambia el `HSITRIM` de A de a un paso (con la técnica del CLK, paso 4) y mira la lectura de B. Busca el trim de A que más se acerca al reloj de B: es **calibrar un nodo contra otro**.

### Qué deberías ver

| Caso | Esperado |
|---|---|
| 4b | 50 000 × (1 + ε_B − ε_A) tics. El valor real ‹por medir› |
| 4c | Cada paso de `HSITRIM` de A mueve la lectura de B en unos **111 tics** (un paso son ~17,8 kHz, ~2200 ppm, según el CLK, paso 4). Si A sube el trim, su HSI va más rápido y B cuenta **menos** |

### Preguntas para pensar

1. B mide el intervalo de A con su propio reloj. ¿Mide f_A, f_B o la razón entre los dos? ¿Puede saber B cuál de los dos está "mal"?
2. ¿Por qué la predicción hecha con el CLK v3 puede fallar por unos cientos de ppm? (Pista: el cristal encendido, paso 6.)
3. Si los relojes difieren 0,5 %, ¿cuánto tarda la fase entre A y B en correrse un intervalo completo de 500 ms?
4. Si calientas una sola placa con la mano, ¿qué esperas ver en B?
5. ¿Para qué es el resistor en serie? ¿Qué pasaría sin él si, por un error, PA6 de B quedara como salida en alto y PA5 de A estuviera en bajo?
6. Con el error medido, ¿qué resolución temporal puede tener un código por intervalos entre estos dos nodos sin calibrar? ¿Y calibrando con `HSITRIM`?

### Para comparar

El paso 3 del CLK (el mismo cálculo, con el RTC como regla) y el E4 de la guía de conceptos (paso 10).

---

## Etapa 5: E4b, sinapsis A → B

**Objetivo:** la neurona A, con corriente propia, dispara de forma periódica. Sus *spikes* llegan a la neurona B, que no tiene corriente propia y los integra con un peso `w`. Es la primera **sinapsis** entre dos chips.

### La idea

```
Neurona A (I = 100, w = 0) ─ PA5 ──[1 kΩ]──► PA6 ─ Neurona B (I = 0, peso w) ─ printf: u y disparos de B
```

Las dos placas usan el programa de la etapa 3 con parámetros distintos. B, además, puede medir el ISI de A con la captura de la etapa 2.

### 5a. El peso mínimo

Empieza con `w` bajo y súbelo. ¿Desde qué `w` dispara B?

### 5b. La escalera n : 1

Entre el peso mínimo y θ, B dispara cada n *spikes* de A. Anota n para cada `w`.

### 5c. El reloj de A visto desde B

Con la captura de TIM3, B mide el ISI de A. ¿Da 16 ms justos? Compáralo con lo que mediste en la etapa 4.

### Qué deberías ver

Con A en `I = 100` (un *spike* cada 16 tics) y B con k = 4 y θ = 1000 (según `sim_lif.py`):

| `w` de B | ≤ 620 | 640 | 650 | 660 | 700 | 800 | 1000 |
|---|---|---|---|---|---|---|---|
| *Spikes* de A por cada disparo de B | nunca dispara | 6 | 5 | 4 | 3 | 2 | 1 |

En la placa real, los 16 tics de A no miden lo mismo que 16 tics de B (etapa 4). Cerca de los bordes de cada escalón, el valor de n puede alternar.

### Preguntas para pensar

1. ¿Cuál es el peso mínimo para que B dispare? Calcúlalo con la fórmula de 3b y compáralo con lo medido.
2. ¿Por qué con ciertos pesos B dispara cada 2 o 3 *spikes* de A? ¿El patrón es estable?
3. ¿Qué representa `w` en una sinapsis biológica? ¿Dónde "vive" `w`: en A, en B o en el cable?
4. Si A y B tuvieran exactamente el mismo reloj, ¿cambiaría algo? ¿Cuándo importa el error de la etapa 4?
5. ¿Cómo harías una sinapsis **inhibitoria** con un solo cable?

---

## Etapa 6: E4c, acoplamiento mutuo y sincronización

**Objetivo:** conectar las dos neuronas en los dos sentidos, cada una con su propia corriente (las dos disparan solas), y ver si el acoplamiento las **sincroniza**, como las luciérnagas. Es el modelo de osciladores acoplados por pulsos de Mirollo y Strogatz [R18, por revisar], y el mismo fenómeno que el enganche HSI ↔ HSE del CLK, paso 6, pero entre dos chips.

### La idea

```
Placa A                                   Placa B
neurona A ─ PA5 ──[1 kΩ]──► PA6 ─ neurona B
neurona A ─ PA6 ◄──[1 kΩ]── PA5 ─ neurona B
GND ──────────────────────────── GND
```

- **El mismo programa y los mismos parámetros en las dos placas:** neuronas más lentas, para tener resolución de fase. Con k = 6, θ = 10 000 e `I = 200`, el ISI es de 96 tics. Así, la única diferencia entre A y B es su reloj HSI.
- **La fase**, medida en B: cuando B dispara, lee `TIM3->CNT`, que cuenta desde el último *spike* de A, porque la captura en modo reset reinicia el contador. Divide por el ISI de A (`CH1CVR`): φ = 0 significa que disparan juntas.

### 6a. Sin acoplamiento (`w = 0`)

La fase se corre de forma continua. **Predice** cada cuánto vuelven a coincidir: T_pulso ≈ T / |ε_A − ε_B|, con el ε de la etapa 4.

### 6b. Con acoplamiento excitatorio

Sube `w` en las dos placas: 100, 300 y 1000. ¿La fase se fija? ¿En qué valor?

### 6c. ¿Hasta dónde aguanta el enganche?

Con `w` fijo, cambia el `I` de A para alejar su período del de B. ¿Desde qué diferencia se suelta el enganche?

### Qué deberías ver

Según `sim_lif.py`, con una simulación ideal (relojes 0,5 % distintos, *spike* instantáneo, sin período refractario):

| `w` | Fase de B respecto de A (últimos 20 s) |
|---|---|
| 0 | Recorre todo el ciclo (de 0 a 1): no hay enganche |
| 100, 300 o 1000 | Entre 0 y 0,011: B dispara apenas después de A, enganchadas casi en fase |

En la placa real, el retardo de la interrupción y la falta de período refractario pueden cambiar el resultado: ‹por medir›.

### Preguntas para pensar

1. Sin acoplamiento, ¿cada cuánto vuelven a coincidir los *spikes*? Calcúlalo con los ISI medidos.
2. ¿Por qué un empujón excitatorio adelanta el disparo de la neurona que lo recibe? ¿Por qué eso tiende a juntarlas?
3. ¿Qué pasa cuando las dos disparan en el mismo tic? ¿Se vuelven a excitar entre sí? (Pista: el período refractario.)
4. Compara con el enganche HSI ↔ HSE del CLK, paso 6: ¿qué es igual y qué es distinto?
5. En una red sin reloj global, ¿es bueno o malo que las neuronas se sincronicen solas?
6. ¿Cómo escala esto a 3 o más placas, con un cable por sinapsis? ¿Cuándo convendría pasar a mensajes con la dirección de la neurona (UART o SPI)?

---

## Mis notas

Las respuestas a las preguntas van en [`README.md`](README.md). Aquí puedes anotar lo que quieras recordar de cada etapa.
