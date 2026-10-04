# CLK_projects: preguntas del estudio del reloj

Aquí se juntan las **preguntas para pensar** de cada paso del estudio del reloj del CH32V203K8T6, con espacio para tus respuestas. Cada vez que se agrega un paso nuevo, sus preguntas se suman al final.

- La **guía de estudio** de cada paso (lectura previa, qué hacer, qué deberías ver) está en [`../CLK_CH32V203K8T_v1a/README.md`](../CLK_CH32V203K8T_v1a/README.md).
- Lo que se **midió** en cada paso está en la [bitácora](../../../docs/bitacora.md), y los dibujos de cada bloque en el [esquema lógico](../../../docs/esquema_logico/README.md).
- Cuando respondas, cambia ⬜ por ✅ y avísale a Claude si quieres revisar la respuesta juntos.

| Paso | Proyecto | Preguntas | Respondidas |
|---|---|---|---|
| 1 | `CLK_CH32V203K8T_v1a`, `_v1b`, `_v1c` (en `firmware/manual/`) | 7 | 0 |
| 2 | `CLK_projects/CLK_CH32V203K8T_v2` | 5 | 0 |
| 3 | `CLK_projects/CLK_CH32V203K8T_v3` | 6 | 0 |
| 4 | `CLK_projects/CLK_CH32V203K8T_v4` | 6 | 0 |
| 5 | `CLK_projects/CLK_CH32V203K8T_v5` | 6 | 0 |
| 6 | `CLK_projects/CLK_CH32V203K8T_v6` | 7 | 0 |

---

## Paso 1: la fuente del reloj del sistema

Datos: la salida de 1a y 1b (bitácora del 2026-10-03 y del 2026-10-04), el recorrido del 1c con el depurador (guía, paso 1, y bitácora del 2026-10-04), las láminas 3, 5 y 6 del esquema lógico, y `SystemCoreClockUpdate()` en la l. 130 de `User/system_ch32v20x.c`.

**1.1** ⬜ ¿Por qué `SystemClk` sigue diciendo `96000000` tanto con el cristal (1a) como con el HSI (1b), aunque tu HSI va a −0,48 %? ¿`SystemCoreClockUpdate()` mide la frecuencia o la calcula?

> Tu respuesta:

**1.2** ⬜ `SetSysClockTo96_HSI()` usa `RCC_PLLSRC_HSI_Div2`, o sea HSI ÷ 2 → 4 MHz × 12 = 48 MHz. ¿Por qué el sistema termina igual en 96 MHz? ¿Qué bit lo evita?

> Tu respuesta:

**1.3** ⬜ Con la configuración HSI (1b), ¿el cristal está encendido? Y con la configuración HSE (1a), ¿se apaga el HSI?

> Tu respuesta:

**1.4** ⬜ (1c) En la traza, justo después de `PLLON = 1`, `PLLRDY` todavía vale 0 (fila 4). Con el depurador, ¿alcanzas a ver ese estado al avanzar línea por línea? ¿Por qué?

> Tu respuesta:

**1.5** ⬜ (1c) ¿En qué orden aparecen `SW = 2` y `SWS = 2`? ¿Alguna vez los ves distintos?

> Tu respuesta:

**1.6** ⬜ (1c) Compara la secuencia con HSI (traza del v1c, lámina 6) con la del cristal (sección 10 de la sesión del 2026-10-03): ¿qué pasos son iguales y cuáles cambian?

> Tu respuesta:

**1.7** ⬜ (1c) En la primera corrida con el depurador desapareció la fila 0 de la traza, y después el chip, corriendo solo, no llegaba a `main()`. En la flash, en 0x450, había `0x9002` (`c.ebreak`) en lugar de `0x3741` (`jal traza`). ¿Cómo pone un breakpoint el depurador, y por qué puede quedar pegado en la flash si la sesión se corta con el programa corriendo? ¿Cómo lo detectas y cómo lo arreglas?

> Tu respuesta:

---

## Paso 2: la regla, el RTC contando el cristal

Datos: la salida del v2 (bitácora del 2026-10-04), las láminas 7 y 8 del esquema lógico, y la nota de `RTCSEL` en la pág. 56 del manual.

**2.1** ⬜ ¿Por qué no da 15 625 tics por segundo? ¿Quién mide a quién?

> Tu respuesta:

**2.2** ⬜ ¿Por qué hay que resetear el dominio de respaldo (`BKP_DeInit()`) cada vez que arranca el programa? Piensa qué pasa al flashear de nuevo.

> Tu respuesta:

**2.3** ⬜ La constante se llama `RCC_RTCCLKSource_HSE_Div128`, pero en tu chip divide por 512. ¿Cómo lo detecta `rtc_init()` de `claude/RelojHSI` con el registro `0x40022030`?

> Tu respuesta:

**2.4** ⬜ ¿Dónde se pone el `printf` para que su tiempo no entre en la medición? A 115 200 baudios, 25 caracteres tardan unos 2 ms, o sea unos 34 tics.

> Tu respuesta:

**2.5** ⬜ Al encender el cristal para usarlo de regla, ¿cambia el HSI que estás midiendo? (Se responde en el paso 6.)

> Tu respuesta:

---

## Paso 3: ventana precisa con TIM1

Datos: la salida del v3 (bitácora del 2026-10-04), la lámina 4 del esquema lógico, y las págs. 214 y 238 del manual.

**3.1** ⬜ ¿Por qué el auto-reload es N − 1 y no N? El ejemplo oficial de WCH usa `TIM_Period = 10000` y queda con 100 ppm de error.

> Tu respuesta:

**3.2** ⬜ ¿Por qué hay que descartar la primera ventana?

> Tu respuesta:

**3.3** ⬜ ¿Por qué los tics por ventana varían entre valores vecinos? ¿Qué pasaría con ventanas de 1 s (15 625 tics esperados)?

> Tu respuesta:

**3.4** ⬜ ¿Qué gana el paso 3 respecto del paso 2? Piensa en quién mide el tiempo, si hay huecos entre mediciones y qué hace la CPU mientras tanto.

> Tu respuesta:

**3.5** ⬜ ¿Por qué no se imprime dentro de la interrupción?

> Tu respuesta:

**3.6** ⬜ El paso 3 coincidió con el paso 2 (−0,49 % y −0,48 %) y no con RelojHSI (−0,55 %). ¿Qué explicaría los ~700 ppm de diferencia? El paso 4 dio una pista: toda la curva de `HSITRIM` se corrió lo mismo.

> Tu respuesta:

---

## Paso 4: la perilla `HSITRIM`

Datos: la tabla del barrido del v4 (bitácora del 2026-10-04), la tabla E2 de `claude/RelojHSI` (guía de conceptos, paso 10) y la pág. 42 del manual.

**4.1** ⬜ ¿Cada paso es de "unos 20 kHz", como dice el manual? ¿Son todos iguales?

> Tu respuesta:

**4.2** ⬜ El manual dice que con 16 el HSI queda en 8 MHz ±0,25 %. ¿Se cumple en tu chip, a temperatura ambiente?

> Tu respuesta:

**4.3** ⬜ El rango no es simétrico (de −4,01 % a +2,88 %). Si el trim se suma a `HSICAL = 110`, ¿qué te dice eso de la calibración de fábrica de tu chip?

> Tu respuesta:

**4.4** ⬜ ¿Por qué mover el trim de a un paso? ¿Y por qué descartar la ventana siguiente a cada cambio?

> Tu respuesta:

**4.5** ⬜ ¿Qué tiene de raro el trim 18? En el monitor, las ventanas alternan 7813/7812 sin repetirse durante 23 s. ¿Qué significa eso? (Pista: el paso 6.)

> Tu respuesta:

**4.6** ⬜ Para el computador neuromórfico: con pasos de ~0,22 %, ¿con qué precisión podrías igualar el ritmo de dos nodos?

> Tu respuesta:

---

## Paso 5: el `BRR` de la UART

Datos: la salida del v5 (bitácora del 2026-10-04), las págs. 294–295 y 303 del manual, la tabla de precisión del HSI del datasheet (pág. 47) y las láminas 1 y 4 del esquema lógico.

**5.1** ⬜ ¿Esto mide la tolerancia del CH32 o la del WCH-LinkE? ¿Cómo medirías la del CH32? (Pista: USART2 recibe por PA3.)

> Tu respuesta:

**5.2** ⬜ ¿Por qué con `HSITRIM` solo (paso 4) no alcanza para romper la UART?

> Tu respuesta:

**5.3** ⬜ Una trama 8N1 tiene 10 bits y el receptor muestrea cerca del centro de cada uno. ¿Cuánto error acumulado aguanta hasta el último bit? Compáralo con lo medido.

> Tu respuesta:

**5.4** ⬜ ¿Por qué el límite puede ser asimétrico?

> Tu respuesta:

**5.5** ⬜ El manual pide que la suma de errores no pase de ~3 %. Con dos nodos con HSI a −1,0 % y +1,6 % (de 0 a 70 °C), ¿alcanza? ¿Y de −40 a 85 °C (±2,2 %)?

> Tu respuesta:

**5.6** ⬜ Para el computador neuromórfico: ¿conviene la UART entre nodos con HSI, un protocolo que lleve su propio reloj (SPI), o calibrar cada nodo con `HSITRIM`?

> Tu respuesta:

---

## Paso 6: HSE encendido y apagado (el enganche)

Datos: la salida del v6 (bitácora del 2026-10-04), la pág. 56 del manual (LSI y `RTCSEL`), la pág. 47 del datasheet (LSI) y el paso 11 de la guía de conceptos.

**6.1** ⬜ ¿Por qué el LSI sirve de regla aunque sea impreciso (de 25 a 60 kHz)? ¿Qué cancela la medición apagado–encendido–apagado?

> Tu respuesta:

**6.2** ⬜ ¿Por qué hace falta un `BDRST` para pasar el RTC del LSI al HSE?

> Tu respuesta:

**6.3** ⬜ Con el HSE encendido, ¿cuánto se acelera el HSI? ¿Es igual en todos los trims?

> Tu respuesta:

**6.4** ⬜ En el paso 4, el trim 18 alternó 7813/7812 sin repetirse durante 23 s (desvío 0). En el 6b quedó a −7 tics y 9 ventanas repetidas en 32 s, mucho más cerca de 8 MHz que el 17 y el 19, pero sin desvío 0. ¿Qué diferencia hay entre estar **enganchado** y estar solo **"tironeado"** hacia la frecuencia del cristal (*pulling*)?

> Tu respuesta:

**6.5** ⬜ ¿Por qué medir el HSI con el cristal encendido no da la frecuencia que tendría un nodo sin cristal?

> Tu respuesta:

**6.6** ⬜ Para el computador neuromórfico: si dos osciladores cercanos se enganchan solos, ¿qué podría pasar con dos CH32 conectados (E4)? ¿Es bueno o malo para una red sin reloj global?

> Tu respuesta:

**6.7** ⬜ (6c) ¿La salida MCO cambia la frecuencia del HSI? ¿Explica los ~700 ppm de diferencia con RelojHSI?

> Tu respuesta:
