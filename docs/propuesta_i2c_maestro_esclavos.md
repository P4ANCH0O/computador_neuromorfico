# Propuesta: comunicación entre chips por I2C, un maestro y M esclavos

**Estado:** propuesta del 2026-12-04, pendiente de que el usuario la apruebe. Todavía no hay código.

## De dónde sale

Hasta hoy, las placas se comunicaban con *spikes* sueltos: PA5 de una placa → PA6 de la otra, con EXTI (`claude/NEU_projects/NEU_CH32V203K8T_v1_comentado`). Es totalmente asíncrono, porque cada chip corre con su propio HSI y el pulso no lleva reloj. El problema es que no escala: cada conexión nueva necesita su propio cable y su propio pin.

El profesor propuso pasar a **I2C**: un chip **maestro** y los demás **esclavos**, en un bus de dos hilos compartido, con un reloj que **solo aparece cuando hay un evento** en algún esclavo. La meta es que el mismo proyecto sirva para **M esclavos** sobre un solo maestro.

La guía `docs/paso_a_paso_comunicacion_placas.md` (PA5 → PA6 escrita a mano) queda en pausa. No se borra nada: `NEU_CH32V203K8T_v1` sigue como versión cerrada de referencia.

## El punto clave: en I2C, el esclavo no puede iniciar

En I2C, **el reloj SCL siempre lo genera el maestro**. El esclavo solo responde cuando lo llaman por su dirección [RM, pág. 312, §19.3]. Si un esclavo tiene un *spike*, no tiene cómo empezar una transferencia por SCL/SDA.

Para que "el reloj se llame solo cuando hay un evento", hace falta un **tercer hilo de aviso**. El chip ya lo trae: el pin **SMBA** (*SMBus Alert*) [RM, pág. 311, fig. 19-2; RM, pág. 320, bit `ALERT` de `R16_I2Cx_CTLR1`]:

1. El bus está quieto: **no hay reloj**. Cada chip sigue con su propio HSI, como antes.
2. Un esclavo tiene un evento (un *spike*) y **baja la línea SMBA**.
3. El maestro ve el flanco y recibe una interrupción (`SMBALERT`, que entra por `I2C1_ER` [RM, pág. 318, fig. 19-4; RM, pág. 89, vector 48]).
4. **Recién ahí el maestro genera SCL**: pregunta quién fue, lee el evento y suelta el bus.
5. El esclavo suelta SMBA, y el bus vuelve a quedar sin reloj.

La línea SMBA es de **colector abierto**: cualquier esclavo puede bajarla, y queda en alto solo si nadie la baja (un "OR cableado" de los avisos). Por eso sirve igual para 1 que para M esclavos, sin agregar cables.

**Cómo sabe el maestro quién avisó:** hay dos formas, y la guía haría las dos:

| Forma | Cómo | Ventaja | Costo |
|---|---|---|---|
| **Sondeo** | El maestro lee un registro de estado de cada esclavo, uno por uno | Simple; sirve para entender el bus | Crece con M: con muchos esclavos, la latencia sube |
| **ARA** (*Alert Response Address*, SMBus) | El maestro lee la dirección especial `0x0C`; el esclavo que avisó contesta con su propia dirección. Si avisaron varios, gana el de dirección más baja por el arbitraje de SDA, y el maestro repite hasta que SMBA sube | Una sola lectura, sin importar M. El hardware del CH32 la soporta (`SMBALERT` en modo esclavo = "llegó el encabezado ARA" [RM, pág. 324]) | Hay que configurar el modo SMBus. Detalles de configuración: ‹por confirmar en el chip› |

## Lo que se pierde y cómo se recupera: el tiempo del *spike*

Con el cable PA5 → PA6, el *spike* llegaba al instante. Con I2C, entre el aviso y la lectura pasan la interrupción del maestro y la transferencia: del orden de **0,5 ms a 100 kHz** y **0,13 ms a 400 kHz** (estimado con unos 50 bits de bus para el ARA y la lectura; falta medirlo). Para no perder el momento exacto del *spike*, **el esclavo lo marca con su propio timer** y manda esa marca de tiempo junto con el evento. Esto conecta con las etapas 2 y 4 de NEU (medir el ISI y la diferencia entre los relojes de las placas).

## Hardware

### *Open-drain* (drenador abierto) y *pull-ups* externos

El usuario lo recordaba como "open-algo". El nombre exacto es ***open-drain***, en español **drenador abierto**. Con transistores bipolares se llama ***open-collector*** (colector abierto). No tiene relación con OpenOCD, que es el programa del depurador.

- **Qué es:** el pin solo tiene el transistor que lo conecta a GND. Puede **bajar** la línea a 0, pero **no puede subirla** a 1: cuando "suelta", el pin queda flotando.
- **Quién la sube:** un **resistor de *pull-up*** a 3V3. Si nadie baja la línea, el resistor la deja en 1.
- **Por qué I2C lo usa:** muchos chips comparten el mismo cable. Si uno empujara un 1 mientras otro baja a 0, habría un corto. Con *open-drain*, lo peor que puede pasar es que dos chips bajen la línea a la vez, y eso es inofensivo. Así funcionan el ACK, el arbitraje entre maestros, el *clock stretching* y el aviso por SMBA: la línea vale 0 si **cualquiera** la baja (un AND cableado). En la FPGA sería un bus tri-estado con *pull-up*.
- **En el CH32:** el manual pide configurar SCL y SDA como **salida alternativa *open-drain*** [RM, pág. 134, tabla 10-6]. En la biblioteca de WCH es `GPIO_Mode_AF_OD`.
- **Por qué *pull-ups* externos y no los internos:** los internos son débiles, de 30 a 50 kΩ [DS, pág. 51], y en este chip solo se pueden activar con el pin como **entrada** (`GPIO_Mode_IPU`), no en `GPIO_Mode_AF_OD`. Además, con un resistor alto la línea sube lento, porque tiene que cargar la capacidad del cable. Por eso se usan resistores externos de 1,2 a 4,7 kΩ, **una sola vez por línea** para todo el bus.

### Pines (CH32V203K8T6, LQFP32)

| Señal | Pin | Pin del LQFP32 | Header | Fuente |
|---|---|---|---|---|
| **I2C1_SCL** | **PB6** | 29 | P2, fila 5 (derecha) | [DS, pág. 26] |
| **I2C1_SDA** | **PB7** | 30 | P2, fila 5 (izquierda) | [DS, pág. 26] |
| **I2C1_SMBA** (aviso) | **PB5** | 28 | P2, fila 6 (izquierda) | [DS, pág. 26] |

⚠️ **Los ejemplos de WCH no sirven tal cual.** Todos los ejemplos I2C del paquete EVT [L13, `EVT/EXAM/I2C/*/User/main.c`] usan el *remap* **PB8/PB9**, y el LQFP32 **no tiene PB9** [DS, pág. 26]. En esta placa hay que usar PB6/PB7 sin remap. Tampoco hay I2C2: PB10/PB11 no existen en el LQFP32 [DS, pág. 24]. **Hay un solo I2C**, el I2C1.

💡 PB5 es justo el pin donde estuvo mal puesto un cable el 2026-12-03 (fila 6 de P2, ver `docs/pendiente_avance_2026-12-03.md`).

### Montaje para dos placas (A maestro, B esclavo)

| Conexión | Detalle |
|---|---|
| PB6 de A ↔ PB6 de B | SCL |
| PB7 de A ↔ PB7 de B | SDA |
| PB5 de A ↔ PB5 de B | SMBA (aviso) |
| GND de A ↔ GND de B | Siempre |
| **3 resistores de *pull-up*** | Uno de SCL a 3V3, uno de SDA a 3V3 y uno de SMBA a 3V3, **una sola vez para todo el bus** (en la placa A). Sirven los de 1,2 kΩ que ya hay: dan 2,75 mA con el pin en bajo, bajo el máximo de 3 mA del estándar. También sirve cualquiera de 1,2 a 4,7 kΩ |

- Los cables PA5 ↔ PA6 ya no se usan. Se pueden quitar, o dejar para comparar.
- Nunca unir los 3V3 de las dos placas. Los *pull-ups* van solo al 3V3 de A.
- Para M esclavos, cada placa nueva se cuelga de los mismos tres hilos y del GND. No se agregan resistores.

## Un solo programa para todos los chips

Como en los ejemplos de WCH, el **mismo proyecto** sirve para el maestro y para los esclavos. El rol y la dirección se eligen al compilar:

- En MRS2: cambiando un `#define` (`ROL` y `DIRECCION`) arriba de `main.c`.
- Con el `Makefile`: `make flash LINK=<serie> ROL=ESCLAVO DIR=0x21`, así se graban M placas con direcciones distintas sin tocar el código.

Las direcciones de 7 bits van de `0x08` a `0x77` (112 posibles). En la práctica, el límite lo pone la capacidad del bus (400 pF), y para unas pocas placas sobra.

## Plan de versiones (`I2C_projects`)

Siguiendo la convención del repo: `firmware/manual/I2C_projects/` (las versiones del usuario, con `GUIA.md` y `README.md` de preguntas) y `firmware/claude/I2C_projects/` (la referencia de Claude, que se escribe primero y se mira al final).

| Versión | Qué se hace | Qué se debería ver |
|---|---|---|
| **v1** | I2C básico, sin eventos: el maestro escribe un byte al esclavo y lo vuelve a leer, una vez por segundo | El esclavo imprime lo que recibe; el maestro lee lo mismo que escribió. Con la dirección mal puesta, el maestro ve NACK (`AF`) |
| **v2** | Aviso por SMBA: el esclavo genera un *spike* cada 1 s (como NEU v1), baja SMBA y espera. El maestro, **solo al recibir el aviso**, lee el contador del esclavo | Mientras no hay *spikes*, SCL queda quieto (se ve con el analizador lógico o con un LED). Recibidos del maestro = emitidos del esclavo |
| **v3** | Varios esclavos: el maestro identifica quién avisó, primero por **sondeo** y después por **ARA** (`0x0C`) | Con dos direcciones distintas, cada evento llega con la dirección correcta |
| **v4** | Marca de tiempo: el esclavo manda el momento del *spike* medido con su timer, y el maestro calcula el ISI | El ISI del esclavo se recupera aunque la lectura llegue tarde |
| **v5** | Generalización a M: al arrancar, el maestro barre el bus y arma la tabla de esclavos presentes | La tabla muestra todas las placas conectadas |

**Con solo dos placas, cómo se prueba v3:** el periférico del esclavo acepta **dos direcciones de 7 bits** a la vez (`OADDR2`, "dual address" [RM, pág. 310, §19.1]). Así la placa B puede hacer de dos esclavos para la prueba de sondeo. La prueba real de ARA con arbitraje necesita una tercera placa: ‹por confirmar si hay›.

## Lectura previa

| Qué | Dónde |
|---|---|
| Qué es el I2C del CH32, modos, maestro y esclavo | [RM, págs. 310–313, §19.1–19.4] |
| Interrupciones del I2C (eventos y errores, incluido `SMBALERT`) | [RM, pág. 318, fig. 19-4] |
| Registros `CTLR1` (bit `ALERT`, modo SMBus) y `STAR1` (bit `SMBALERT`) | [RM, págs. 320–324] |
| *Clock stretching*: el esclavo puede retener SCL mientras prepara el dato | [RM, págs. 321–322, bit `NOSTRETCH`] |
| Pines PB5, PB6 y PB7 del LQFP32 | [DS, pág. 26] |
| Ejemplos de WCH (adaptarlos a PB6/PB7) | [L13] `EVT/EXAM/I2C/I2C_7bit_Mode/` e `I2C_7bit_Interrupt_Mode/` |

Las páginas del RM son las del visor del PDF local `docs/CH32FV2x_V3xRM-V2.5-EN.pdf` (la página impresa es 5 menos).

## Por decidir con el usuario

1. ¿Se aprueba el aviso por **SMBA** (tres hilos + GND), o el profesor prefiere solo dos hilos (SCL/SDA) con el maestro sondeando?
2. ¿Velocidad: 100 kHz (estándar) o 400 kHz (rápido)?
3. ¿Claude escribe primero la referencia v1 y el usuario sigue con la suya, como en NEU?
4. ¿Hay o habrá una tercera placa para probar el arbitraje de ARA?
