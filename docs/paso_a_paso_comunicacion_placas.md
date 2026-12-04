# Paso a paso: la comunicación PA5 → PA6 entre las placas A y B, escrita a mano en MounRiver

**Para qué:** escribir tú, desde un proyecto vacío, el código que hace que las dos placas se manden *spikes* (etapa 1 de NEU), entender cada línea y dejar un registro con pantallazos y tu explicación.

**Regla de esta guía:** aquí está **qué** hacer y **por qué**, con las funciones de la biblioteca de WCH y las páginas del manual. El código lo escribes tú. La versión de referencia (`firmware/claude/NEU_projects/NEU_CH32V203K8T_v1_comentado/User/main.c`, la que escribió Claude y la que está grabada hoy en las dos placas) **no se abre mientras escribes**. Úsala solo al final de cada paso para comparar, o si te trabas, y en ese caso mira solo la parte indicada.

## Cómo usar esta guía

Cada paso tiene cinco partes:

1. **Qué hacer:** lo que escribes o configuras.
2. **Por qué:** lo que pasa en el chip, con la página del manual de referencia [RM] (`docs/CH32FV2x_V3xRM-V2.5-EN.pdf`).
3. **Comprueba:** lo que tienes que ver para pasar al siguiente.
4. **📸 Pantallazo:** se guarda en `docs/img/paso_a_paso/` con el nombre indicado. Dos formas de sacarlo:
   - Pídelo por voz: *"Jarvis, pantallazo del paso 4a"*, y lo guardo con ese nombre.
   - Con la tecla **Impr**. Quedan en `~/Pictures/screenshot-….png` y después los movemos.
5. **✍️ Tu explicación:** escríbela tú, con tus palabras. También puedes dictármela y la copio tal cual.

**El truco para ir probando por partes:** mientras escribes tu código en la placa A, la placa B **sigue con la versión de referencia**, que ya funciona (verificada el 2026-12-03). B sirve de instrumento:

- Cuando tu **axón** (PA5) funcione, el `recibidos` de **B** empieza a subir.
- Cuando tu **dendrita** (PA6) funcione, el `recibidos` de **A** empieza a subir, con los *spikes* de B.

Al final pones tu mismo programa en B, y las dos placas quedan con tu código.

## Antes de empezar

### El montaje (ya hecho)

| Cable | Header | Resistor |
|---|---|---|
| PA5 de A → PA6 de B | P1, fila 6 | 1,2 kΩ (café-rojo-rojo-rojo) |
| PA5 de B → PA6 de A | P1, fila 6 | 1,2 kΩ (café-rojo-rojo-rojo) |
| GND de A ↔ GND de B | P1, fila 2 | — |

Cuidado: la fila 6 del header **P2** es `PB5 | PB4`, en la misma posición. El 2026-12-03 un cable estaba ahí por error (`docs/pendiente_avance_2026-12-03.md`, prueba 2).

📸 **Foto 0** (con el celular): el cableado entre las dos placas, que se vean los dos resistores y el GND. Nombre: `00-montaje.jpg`.

### Cuál placa es cuál

| Placa | WCH-LinkE (serie) | Puerto serie |
|---|---|---|
| **A** | `6A578F06EFF4` | `/dev/serial/by-id/usb-wch.cn_WCH-Link_6A578F06EFF4-if01` |
| **B** | `77568F06FCF3` | `/dev/serial/by-id/usb-wch.cn_WCH-Link_77568F06FCF3-if01` |

Los nombres `ttyACM0` y `ttyACM1` **cambian de orden** al reconectar: hoy (2026-12-04) A es `ttyACM1` y B es `ttyACM0`, al revés que ayer. Antes de abrir un monitor serie, revisa con `ls -l /dev/serial/by-id/`.

### Flashear una sola placa con las dos conectadas

**MRS2 no deja elegir el WCH-LinkE.** F8 llama a `MRSFunc_FlashOperation()` de su biblioteca `libmcuupdate.so` (en `/usr/share/MRS2/.../components/WCH/Others/CommunicationLib/default/`). Esa función recibe el chip, la velocidad, las operaciones, la dirección y el archivo `.hex`, pero **ningún número de Link ni de serie**, y la biblioteca no lee variables de entorno. Abre el primer WCH-Link que encuentra en el USB (revisado el 2026-12-04 en el código de la extensión `mrs-team.mrs-vscode`). El `flashConfig` del `.wvproj` tampoco tiene un campo para elegirlo.

Con las dos placas conectadas, F8 no avisa ni pregunta: graba **una** de las dos, sin decir cuál en el *Download Output*. No daña nada; en el peor caso, graba la placa que no querías y hay que volver a flashearla. **Para saber cuál grabó:** con los dos monitores serie abiertos, la placa grabada reinicia e imprime el saludo de la plantilla (`SystemClk:…`), y la otra sigue con su tabla como si nada.

Dos formas seguras de elegir:

1. **Desde MRS2:** desconecta el USB del Link de la placa que **no** vas a flashear, pulsa F8 y vuelve a conectarlo. Esa placa reinicia con el programa que ya tenía.
2. **Desde una terminal:** copia el `Makefile` de `NEU_CH32V203K8T_v1` a tu proyecto y usa `make flash LINK=6A578F06EFF4` (A) o `make flash LINK=77568F06FCF3` (B). Termina con `make clean`.

### Ver las dos placas a la vez

- **Placa A en MRS2:** `Ctrl+Shift+P` → `open serial terminal` → el puerto de A (ver la tabla).
- **Placa B en una terminal:** `picocom -b 115200 /dev/serial/by-id/usb-wch.cn_WCH-Link_77568F06FCF3-if01` (se sale con `Ctrl+A`, `Ctrl+X`).

Un puerto no se puede abrir en dos programas a la vez. ‹por confirmar› si MRS2 abre dos monitores serie al mismo tiempo.

---

## Paso 1: crear el proyecto

**Qué hacer:**

1. En MRS2, abre el asistente *New Project* (menú *File*).
2. Chip **CH32V203K8T6** (serie CH32V203, sin RTOS).
3. *Location*: `firmware/manual/NEU_projects/`. Nombre según la guía: `NEU_CH32V203K8T_v1`. Ese nombre quedó libre el 2026-12-04, cuando la versión que escribió Claude se movió a `firmware/claude/NEU_projects/NEU_CH32V203K8T_v1_comentado`. El proyecto del usuario se creó ese día con el nombre por defecto, `CH32V203K8T`.
4. Compila la plantilla con **F7**, sin cambiar nada.

**Por qué:** la plantilla trae todo lo que no es tu programa:

- `Startup/startup_ch32v20x_D6.S`: el arranque y la **tabla de vectores**, con los nombres de todas las interrupciones.
- `Ld/Link.ld`: dónde va cada cosa en la flash y en la RAM.
- `Peripheral/`: la biblioteca de WCH (`GPIO_Init`, `EXTI_Init`…).
- `Debug/debug.c`: `printf` por USART1 (PA9), `Delay_Us` y `Delay_Ms`.

**Comprueba:** el árbol del proyecto tiene `Core`, `Debug`, `Ld`, `Peripheral`, `Startup` y `User`, y el *Build Output* termina sin errores.

⚠️ No arrastres carpetas en el explorador de MRS2. El 2026-12-04 la carpeta `Ld/` del `_v1` apareció movida dentro de `Peripheral/` y el proyecto dejó de compilar.

📸 `01a-asistente.png`: el asistente, con el chip y la ruta.
📸 `01b-arbol-y-build.png`: el árbol del proyecto y el *Build Output* sin errores.

✍️ **Tu explicación:** ¿qué trae la plantilla y para qué sirve cada carpeta?

> …

---

## Paso 2: el reloj desde el HSI

**Qué hacer:** en `User/system_ch32v20x.c`, comenta la línea 25 (`SYSCLK_FREQ_96MHz_HSE`) y descomenta la 32 (`SYSCLK_FREQ_96MHz_HSI`). Compila (F7) y flashea **solo la placa A** (F8).

**Por qué:** cada placa es una neurona con su propio reloj interno, sin cristal. En el CLK (paso 6) viste que con el cristal oscilando el HSI se acelera, y la etapa 4 va a medir justamente la diferencia entre los relojes de las dos placas.

**Comprueba:** en el monitor serie de A sale `SystemClk:96000000` y el mensaje de la plantilla. Mientras tanto, la placa B sigue imprimiendo su tabla de `emitidos` y `recibidos`, pero su `recibidos` **se detuvo**: el programa nuevo de A todavía no emite nada.

📸 `02a-system-c.png`: las líneas 25 y 32 de `system_ch32v20x.c`.
📸 `02b-monitores.png`: el monitor de A (`SystemClk`) y el de B (con `recibidos` detenido).

✍️ **Tu explicación:** ¿por qué el `recibidos` de B se detuvo al flashear A?

> …

---

## Paso 3: las perillas

**Qué hacer:** al principio de `User/main.c`, después del `#include "debug.h"`, define con `#define` dos constantes: el ancho del pulso en microsegundos (`10`) y el período entre *spikes* en milisegundos (`1000`). Ponles nombres claros; en la referencia se llaman `ANCHO_US` y `PERIODO_MS`.

**Por qué:** los experimentos cambian estos números. Con un `#define` se cambian en un solo lugar. El preprocesador reemplaza el nombre por el número **antes** de compilar (CLK v1b).

📸 `03-perillas.png`.

✍️ **Tu explicación:** ¿qué diferencia hay entre un `#define` y una variable?

> …

---

## Paso 4: el axón (PA5 como salida), en la placa A

**Qué hacer:**

1. Crea una función de configuración (por ejemplo `spike_init()`) y llámala en `main()`, después de lo que trae la plantilla (`USART_Printf_Init` y los `printf`).
2. Adentro, **enciende el reloj de GPIOA** con `RCC_APB2PeriphClockCmd(...)`.
3. Declara una estructura `GPIO_InitTypeDef`, iniciada en `{0}`. Llena tres campos:
   - `GPIO_Pin`: el pin 5.
   - `GPIO_Mode`: salida *push-pull*.
   - `GPIO_Speed`: 50 MHz.

   Pásala a `GPIO_Init(GPIOA, ...)` y deja PA5 en 0 con `GPIO_ResetBits`.
4. En el `while(1)` de `main()`:
   1. Sube PA5 con `GPIO_SetBits`.
   2. Espera el ancho con `Delay_Us`.
   3. Bájalo con `GPIO_ResetBits`.
   4. Suma 1 a un contador `emitidos`.
   5. Espera el período con `Delay_Ms`.
   6. Imprime `emitidos` con `printf`.

**Por qué:**

- **Sin reloj, el periférico está apagado:** sus registros no responden. El bit `IOPAEN` de `RCC_APB2PCENR` le da reloj al puerto A [RM, pág. 53].
- ***Push-pull*:** el pin empuja a 3,3 V para el 1 y tira a 0 V para el 0. Queda escrito en los campos `MODE` y `CNF` de PA5 en `GPIOA_CFGLR` [RM, págs. 145–146].
- **`GPIO_SetBits` y `GPIO_ResetBits`** escriben `GPIOA_BSHR` y `GPIOA_BCR` [RM, pág. 147]. Suben o bajan un solo bit sin tocar los demás pines del puerto.

**Comprueba:** F7 sin errores y F8 **solo en la placa A**.

- En el monitor de A, `emitidos` sube 1 por segundo.
- En el de **B**, `recibidos` **vuelve a subir** 1 por segundo: tu axón ya llega a la otra placa por el cable y el resistor.

📸 `04a-spike-init.png`: tu función de configuración.
📸 `04b-while.png`: el `while(1)`.
📸 `04c-monitores.png`: A con `emitidos` subiendo y B con `recibidos` subiendo.

✍️ **Tu explicación:** ¿qué camino recorre un *spike* desde tu `GPIO_SetBits` hasta el contador de B?

> …

**Antes de seguir, predice y prueba:** si cambias el período a 500 ms **solo en A**, ¿qué ves en el monitor de B?

---

## Paso 5: la dendrita (PA6 como entrada, con interrupción), en la placa A

Es el paso más largo. Son cinco partes, y conviene compilar (F7) después de cada una.

### 5a. PA6 como entrada

**Qué hacer:**

1. Agrégale al mismo `RCC_APB2PeriphClockCmd` el reloj de **AFIO** (con un OR `|`).
2. Reutiliza tu estructura de GPIO: cambia `GPIO_Pin` al pin 6 y `GPIO_Mode` a entrada con *pull-down*. Vuelve a llamar a `GPIO_Init`.

**Por qué:**

- **Con *pull-down*,** un cable suelto lee 0 y no ruido [RM, págs. 145–147]. En este modo, el bit 6 de `GPIOA_OUTDR` elige entre *pull-up* y *pull-down*, y la biblioteca lo pone por ti.
- **AFIO hace falta** porque ahí está `AFIO_EXTICR2`, el registro del paso 5b [RM, pág. 156].

### 5b. Conectar PA6 a la línea EXTI 6

**Qué hacer:** llama a `GPIO_EXTILineConfig(...)` con el puerto A y el pin 6 (busca los nombres de las constantes en `Peripheral/inc/ch32v20x_gpio.h`).

**Por qué:** la línea EXTI *n* solo puede venir del pin *n* de algún puerto (PA6, PB6, PC6…) [RM, pág. 130]. Esta función escribe el campo `EXTI6` de `AFIO_EXTICR2`: `0000` = puerto A [RM, pág. 156].

### 5c. Configurar la línea 6 de EXTI

**Qué hacer:**

1. Declara un `EXTI_InitTypeDef` iniciado en `{0}` y llena sus cuatro campos:
   - la línea 6;
   - modo interrupción;
   - flanco de subida;
   - la línea habilitada.

   Llama a `EXTI_Init`. Los nombres de las constantes están en `Peripheral/inc/ch32v20x_exti.h`.
2. **Después**, borra el flag de la línea 6 con `EXTI_ClearITPendingBit`.

**Por qué:**

- **Los registros:** `EXTI_INTENR` decide que la línea pida interrupción, y `EXTI_RTENR` que mire el flanco de subida. Cuando llega el flanco, el hardware pone en 1 el bit 6 de `EXTI_INTFR` [RM, págs. 101–103].
- **El flag se borra antes de habilitar** por si quedó en 1 durante la configuración. Es la misma trampa del `UIF` en el CLK v3.

### 5d. Habilitar la interrupción en el PFIC

**Qué hacer:** declara un `NVIC_InitTypeDef` iniciado en `{0}` y llena sus campos:

- el canal `EXTI9_5_IRQn`;
- prioridad de preempción 1 y subprioridad 1;
- el canal habilitado.

Llama a `NVIC_Init`.

**Por qué:**

- **El PFIC** es el controlador de interrupciones del núcleo RISC-V. La biblioteca lo llama NVIC por herencia de los ARM.
- **PA6 no tiene una interrupción propia:** las líneas EXTI 5 a 9 comparten una sola, `EXTI9_5`, la n.º 39 [RM, págs. 88–89].
- **Se habilita en dos lugares:** en el periférico (5c) y en el PFIC (aquí). Si falta uno, no llega nada.

### 5e. El manejador de la interrupción

**Qué hacer:**

1. Arriba de tus funciones, declara una variable global `recibidos`, de 32 bits sin signo y **`volatile`**, iniciada en 0.
2. Declara el manejador con el atributo de WCH. Esta línea no se deduce, así que va tal cual (también está en `GUIA.md`, 1a, punto 5):

   ```c
   void EXTI9_5_IRQHandler(void) __attribute__((interrupt("WCH-Interrupt-fast")));
   ```
3. Escribe el cuerpo de `EXTI9_5_IRQHandler`. Si `EXTI_GetITStatus` de la línea 6 es distinto de `RESET`:
   1. suma 1 a `recibidos`;
   2. borra el flag con `EXTI_ClearITPendingBit`.
4. En el `while(1)`, después del `Delay_Ms`, copia `recibidos` en una variable local, **una sola vez**, e imprime `emitidos` y esa copia en la misma línea.

**Por qué:**

- **El nombre tiene que ser exacto.** Abre `Startup/startup_ch32v20x_D6.S` y busca `EXTI9_5` con `Ctrl+F`: está en la línea 64 de la tabla de vectores. Si lo escribes mal, la CPU salta al manejador por defecto, que es un lazo infinito, y el chip se cuelga.
- **`volatile`:** la variable la escribe la interrupción y la lee `main()`. Sin `volatile`, el compilador puede guardar una copia en un registro de la CPU y no ver los cambios.
- **El flag se borra escribiendo un 1** [RM, pág. 103]. Si no se borra, la interrupción se repite sin parar.
- **Se pregunta por la línea 6** porque el mismo manejador atiende las líneas 5 a 9.

### Comprueba el paso 5

F8 **solo en la placa A** (B sigue con la referencia):

| Monitor | Qué tiene que pasar |
|---|---|
| A | `emitidos` y `recibidos` suben juntos, 1 por segundo. Los `recibidos` de A son los *spikes* de B |
| B | `recibidos` sigue subiendo, con los *spikes* de A |

**Si algo falla:**

| Síntoma | Revisa |
|---|---|
| El `recibidos` de A se queda en 0 | El reloj de AFIO, `GPIO_EXTILineConfig`, los dos lugares de habilitación (5c y 5d) y el cable de B → A |
| A deja de imprimir (colgado) | El nombre del manejador, letra por letra, contra la línea 64 del *startup* |
| El `recibidos` de A se dispara o A queda lento | El borrado del flag dentro del manejador |

📸 `05a-entrada-y-exti.png`: la configuración de PA6, AFIO y EXTI.
📸 `05b-nvic.png`: la configuración del PFIC.
📸 `05c-manejador.png`: la variable `volatile` y el manejador.
📸 `05d-startup-l64.png`: la línea 64 de `startup_ch32v20x_D6.S`.
📸 `05e-monitores.png`: A con `recibidos` subiendo.

✍️ **Tu explicación:** cuenta, en orden, qué pasa desde que el pulso de B llega a PA6 hasta que `recibidos` de A sube en 1.

> …

---

## Paso 6: tu código también en la placa B

**Qué hacer:** flashea **el mismo programa**, sin cambiar nada, en la placa B.

**Por qué:** las dos neuronas son iguales: cada una tiene un axón (PA5) y una dendrita (PA6). Los cables deciden quién escucha a quién.

**Comprueba:** en los dos monitores, `emitidos` y `recibidos` suben 1 por segundo. Ya no queda código de referencia corriendo.

📸 `06-dos-placas.png`: los dos monitores a la vez.

✍️ **Tu explicación:** ¿por qué sirve el mismo programa en las dos placas?

> …

---

## Paso 7: experimentos para entenderlo

Antes de cada uno, **escribe tu predicción** y después compárala con lo que ves.

| # | Cambio | Tu predicción | Lo que viste |
|---|---|---|---|
| 1 | Período de 500 ms **solo en A** | | |
| 2 | Desconectar el cable PA5 de A → PA6 de B (sin tocar el otro) | | |
| 3 | Flanco de subida **y** bajada en la EXTI de A | | |
| 4 | PA6 de A flotante en vez de *pull-down*, con el cable PA5 de B → PA6 de A desconectado, y tocar el pin con el dedo | | |

📸 `07-experimento-N.png`: uno por experimento.

---

## Paso 8: cerrar

1. Si usaste `make`, termina con `make clean`.
2. Compara tu `main.c` con la referencia y anota las diferencias que encuentres. Eso también va al registro.
3. Pídeme el *commit* (proyecto, esta guía y los pantallazos) y la entrada de la bitácora.

## Lo que queda en el registro

| Paso | Pantallazos | Explicación |
|---|---|---|
| 0 | `00-montaje.jpg` | — |
| 1 | `01a-asistente.png`, `01b-arbol-y-build.png` | ☐ |
| 2 | `02a-system-c.png`, `02b-monitores.png` | ☐ |
| 3 | `03-perillas.png` | ☐ |
| 4 | `04a-spike-init.png`, `04b-while.png`, `04c-monitores.png` | ☐ |
| 5 | `05a` a `05e` | ☐ |
| 6 | `06-dos-placas.png` | ☐ |
| 7 | `07-experimento-1.png` a `07-experimento-4.png` | ☐ (tabla) |
