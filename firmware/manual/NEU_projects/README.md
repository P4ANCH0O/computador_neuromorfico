# NEU_projects: preguntas del estudio de las neuronas y los *spikes*

Aquí se juntan las **preguntas para pensar** de cada etapa de la [guía](GUIA.md), con espacio para tus respuestas. Son las mismas que están al final de cada etapa en la guía.

- Lo que se **midió** en cada etapa queda en la [bitácora](../../../docs/bitacora.md).
- Cuando respondas, cambia ⬜ por ✅ y avísale a Claude si quieres revisar la respuesta juntos.

| Etapa | Proyecto | Preguntas | Respondidas |
|---|---|---|---|
| 1 | `NEU_CH32V203K8T_v1` | 6 | 0 |
| 2 | `NEU_CH32V203K8T_v2` | 6 | 0 |
| 3 | `NEU_CH32V203K8T_v3` | 6 | 0 |
| 4 | `NEU_CH32V203K8T_v4` | 6 | 0 |
| 5 | `NEU_CH32V203K8T_v5` | 5 | 0 |
| 6 | `NEU_CH32V203K8T_v6` | 6 | 0 |

---

## Etapa 1: el *spike*, salida por PA5, entrada por PA6 con EXTI

Datos: tu salida de la etapa 1, las págs. 99–103 y 130–156 del RM, y `Startup/startup_ch32v20x_D6.S` (l. 64 y 146–201).

**1.1** ⬜ ¿Por qué el contador `recibidos` tiene que ser `volatile`? ¿Qué podría hacer el compilador si no lo es?

> Tu respuesta:

**1.2** ⬜ ¿Qué pasa si no borras el flag en el manejador? ¿Y si escribes mal el nombre del manejador? (Pista: en el arranque, todos los manejadores que no defines caen en el mismo lazo infinito, l. 146–201. Es el lazo donde quedó el chip en el CLK 1c.)

> Tu respuesta:

**1.3** ⬜ `EXTI9_5` atiende las líneas 5 a 9. Si llegaran *spikes* por PA6 y por PA7, ¿cómo sabrías cuál fue?

> Tu respuesta:

**1.4** ⬜ Pull-down o flotante: ¿qué representa un cable suelto en una red de neuronas, y qué debería "oír" la neurona?

> Tu respuesta:

**1.5** ⬜ ¿Cuánto tarda desde el flanco hasta que entra el manejador? ¿Cómo lo medirías? (Se responde en la etapa 2.)

> Tu respuesta:

**1.6** ⬜ Si el receptor solo **cuenta** *spikes*, ¿qué información se pierde?

> Tu respuesta:

---

## Etapa 2: medir el tiempo entre *spikes* con la captura de TIM3

Datos: tu salida de la etapa 2, la Figura 3-3 (RM, pág. 33) y las págs. 249–270 del RM.

**2.1** ⬜ ¿Por qué el control de 2a tiene que dar exacto, aunque el HSI vaya a −0,48 %? ¿Qué cambia cuando el emisor está en otra placa?

> Tu respuesta:

**2.2** ⬜ Rango y resolución: con tics de 10 µs, ¿cuál es el ISI más largo que puedes medir? ¿Y la resolución relativa en un ISI de 100 ms? ¿Cómo medirías ISI de varios segundos sin perder resolución? (Pista: la interrupción de *update* de TIM3.)

> Tu respuesta:

**2.3** ⬜ ¿Por qué es peor leer `TIM3->CNT` dentro del manejador de EXTI que usar la captura por hardware? ¿Qué le agrega al instante medido?

> Tu respuesta:

**2.4** ⬜ La pág. 249 dice `CC1S = 10b`, y las págs. 250 y 266 dicen `01b`. ¿Cómo decides cuál vale?

> Tu respuesta:

**2.5** ⬜ ¿Qué pasa con `CC1OF` si llegan dos *spikes* antes de que leas `CH1CVR`? ¿Qué significa eso para una neurona que recibe ráfagas?

> Tu respuesta:

**2.6** ⬜ ¿Para qué sirve el filtro `IC1F`? ¿Qué pasaría con un cable largo y ruidoso entre dos placas?

> Tu respuesta:

---

## Etapa 3: una neurona LIF

Datos: tu salida de la etapa 3, `firmware/claude/NEU_projects/sim_lif.py` y el §1.3 de *Neuronal Dynamics* [R22].

**3.1** ⬜ ¿Por qué `u -= u >> k` es una fuga exponencial? ¿Qué τ da k = 4 con tics de 1 ms?

> Tu respuesta:

**3.2** ⬜ La reobase: ¿por qué con `I = 60` nunca dispara, aunque cada tic sume 60?

> Tu respuesta:

**3.3** ⬜ En 3b, los mismos *spikes* hacen disparar o no según qué tan juntos lleguen. ¿Qué "calcula", entonces, la neurona?

> Tu respuesta:

**3.4** ⬜ ¿Por qué la neurona avanza con un tic fijo y no solo cuando llega un *spike*? ¿Cómo sería la versión dirigida por eventos, usando la solución exacta exp(−Δt/τ) de la ec. 1.6?

> Tu respuesta:

**3.5** ⬜ Si el HSI de esta placa va 0,5 % más lento, ¿cambia el comportamiento de la neurona? ¿Y visto desde otra placa?

> Tu respuesta:

**3.6** ⬜ Con enteros, `u >> 4` vale 0 cuando `u < 16`. ¿Qué efecto tiene eso sobre la fuga? ¿Cómo lo evitarías?

> Tu respuesta:

---

## Etapa 4: E4a, el reloj de la otra placa

Datos: la lectura de la placa B en la etapa 4, tus mediciones del CLK v3 en las dos placas y la guía del CLK (pasos 3, 4 y 6).

**4.1** ⬜ B mide el intervalo de A con su propio reloj. ¿Mide f_A, f_B o la razón entre los dos? ¿Puede saber B cuál de los dos está "mal"?

> Tu respuesta:

**4.2** ⬜ ¿Por qué la predicción hecha con el CLK v3 puede fallar por unos cientos de ppm? (Pista: el cristal encendido, paso 6.)

> Tu respuesta:

**4.3** ⬜ Si los relojes difieren 0,5 %, ¿cuánto tarda la fase entre A y B en correrse un intervalo completo de 500 ms?

> Tu respuesta:

**4.4** ⬜ Si calientas una sola placa con la mano, ¿qué esperas ver en B?

> Tu respuesta:

**4.5** ⬜ ¿Para qué es el resistor en serie? ¿Qué pasaría sin él si, por un error, PA6 de B quedara como salida en alto y PA5 de A estuviera en bajo?

> Tu respuesta:

**4.6** ⬜ Con el error medido, ¿qué resolución temporal puede tener un código por intervalos entre estos dos nodos sin calibrar? ¿Y calibrando con `HSITRIM`?

> Tu respuesta:

---

## Etapa 5: E4b, sinapsis A → B

Datos: la salida de la placa B en la etapa 5, la fórmula de la etapa 3b y `sim_lif.py`.

**5.1** ⬜ ¿Cuál es el peso mínimo para que B dispare? Calcúlalo con la fórmula de 3b y compáralo con lo medido.

> Tu respuesta:

**5.2** ⬜ ¿Por qué con ciertos pesos B dispara cada 2 o 3 *spikes* de A? ¿El patrón es estable?

> Tu respuesta:

**5.3** ⬜ ¿Qué representa `w` en una sinapsis biológica? ¿Dónde "vive" `w`: en A, en B o en el cable?

> Tu respuesta:

**5.4** ⬜ Si A y B tuvieran exactamente el mismo reloj, ¿cambiaría algo? ¿Cuándo importa el error de la etapa 4?

> Tu respuesta:

**5.5** ⬜ ¿Cómo harías una sinapsis **inhibitoria** con un solo cable?

> Tu respuesta:

---

## Etapa 6: E4c, acoplamiento mutuo y sincronización

Datos: la fase medida en la etapa 6, `sim_lif.py`, el paso 11 de la guía de conceptos y [R18].

**6.1** ⬜ Sin acoplamiento, ¿cada cuánto vuelven a coincidir los *spikes*? Calcúlalo con los ISI medidos.

> Tu respuesta:

**6.2** ⬜ ¿Por qué un empujón excitatorio adelanta el disparo de la neurona que lo recibe? ¿Por qué eso tiende a juntarlas?

> Tu respuesta:

**6.3** ⬜ ¿Qué pasa cuando las dos disparan en el mismo tic? ¿Se vuelven a excitar entre sí? (Pista: el período refractario.)

> Tu respuesta:

**6.4** ⬜ Compara con el enganche HSI ↔ HSE del CLK, paso 6: ¿qué es igual y qué es distinto?

> Tu respuesta:

**6.5** ⬜ En una red sin reloj global, ¿es bueno o malo que las neuronas se sincronicen solas?

> Tu respuesta:

**6.6** ⬜ ¿Cómo escala esto a 3 o más placas, con un cable por sinapsis? ¿Cuándo convendría pasar a mensajes con la dirección de la neurona (UART o SPI)?

> Tu respuesta:
