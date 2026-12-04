# Para agregar al avance (2026-12-03)

Notas pedidas por el usuario para pasarlas después al avance. Son dos temas: las interrupciones que usa NEU y la prueba de la conexión entre las dos placas.

## 1. Las interrupciones del proyecto NEU

### Cómo llega un *spike* a la interrupción (etapa 1)

```
PA6 ─► AFIO_EXTICR2 (EXTI6 = puerto A) ─► EXTI línea 6: flanco de subida ─► flag en EXTI_INTFR (bit 6)
    ─► PFIC: interrupción EXTI9_5 (n.º 39) ─► la CPU salta a EXTI9_5_IRQHandler()
```

1. **AFIO elige el puerto.** La línea EXTI 6 puede venir del pin 6 de cualquier puerto (PA6, PB6…). `GPIO_EXTILineConfig()` escribe `AFIO_EXTICR2` para que sea PA6 [RM, pág. 156].
2. **EXTI detecta el flanco.** Con `EXTI_RTENR` mira el flanco de subida, y con `EXTI_INTENR` la línea pide interrupción. Cuando llega el flanco, el hardware pone en 1 el bit 6 de `EXTI_INTFR` [RM, págs. 101–103].
3. **El PFIC atiende el pedido.** Es el controlador de interrupciones del núcleo; la biblioteca de WCH lo llama NVIC. Las líneas EXTI 5 a 9 comparten una sola interrupción, `EXTI9_5` [RM, págs. 88–89]. Por eso hay que habilitarla en dos lugares: en EXTI y en el PFIC (`NVIC_Init`).
4. **El manejador.** La CPU busca la dirección en la tabla de vectores (`Startup/startup_ch32v20x_D6.S`, l. 64) y ejecuta `EXTI9_5_IRQHandler()`. Adentro, el código revisa que haya sido la línea 6, suma 1 a `recibidos` y borra el flag escribiendo un 1. Si no lo borra, la interrupción se repite sin parar.

El código comentado línea por línea está en `firmware/claude/NEU_projects/NEU_CH32V203K8T_v1_comentado/User/main.c` (lo escribió Claude a pedido del usuario; hasta el 2026-12-04 estaba en `manual/`) (`EXTI9_5_IRQHandler` y `spike_init()`).

### Cuáles se usan

| Interrupción | N.º [RM, pág. 89] | Manejador | Quién la dispara | Para qué | Etapas |
|---|---|---|---|---|---|
| **EXTI9_5** (línea 6) | 39 | `EXTI9_5_IRQHandler` | Flanco de subida en PA6 | Contar los *spikes* que llegan a la "dendrita" | 1 (en uso), 2c, 3b, 5, 6 |
| **TIM2** (*update*) | 44 | `TIM2_IRQHandler` | El desborde de TIM2 | Generador de *spikes* (etapas 2 y 4) y tic de 1 ms de la neurona LIF (etapas 3, 5 y 6) | 2 a 6 (planificada) |
| **TIM3** (captura CC1) | 45 | `TIM3_IRQHandler` | Flanco en PA6 = `TIM3_CH1` | Medir el intervalo entre *spikes* (ISI) por hardware | 2, 4, 5c, 6 (planificada) |

Hoy, en la etapa 1, **la única interrupción activa es EXTI9_5**. Las de TIM2 y TIM3 están en la guía (`GUIA.md`, etapas 2 y 3) y todavía no se programan.

**Lo que no es interrupción, aunque lo parezca:**

- `Delay_Us()` y `Delay_Ms()` usan el SysTick, pero **esperando en un lazo** a que suba su flag (`Debug/debug.c`, l. 54). No usan una interrupción.
- `printf` por USART1 también espera en un lazo.
- `NMI_Handler` y `HardFault_Handler` (`User/ch32v20x_it.c`) son excepciones de falla que trae la plantilla. El proyecto no las usa a propósito.

En el estudio del reloj se usó además `TIM1_UP_IRQHandler` (CLK v3), que es la base del generador de la etapa 2.

## 2. Prueba de la conexión entre las dos placas

**Montaje que describió el usuario:** cables PA5 ↔ PA6 en las dos placas, GND común y un resistor café-rojo-rojo-rojo (1,2 kΩ, 2 %).

**Prueba 1, con el firmware de la etapa 1.** Se flasheó `NEU_CH32V203K8T_v1` en las dos placas. Cada una emite un *spike* por segundo por PA5 y cuenta lo que llega a PA6. Resultado después de 17 a 19 *spikes*: **0 recibidos en las dos placas**.

**Prueba 2, con el depurador** (dos OpenOCD a la vez, uno por WCH-LinkE). Se puso en alto un pin de una placa por vez y se leyó `GPIOx_INDR` de la otra, con todos los pines libres como entrada con pull-down:

| Pin en alto | La otra placa ve |
|---|---|
| PA5 de A | nada |
| **PB5 de A** | **PA6 de B** |
| PA5 de B | nada (ni PA6 ni ningún otro pin libre de A) |
| PA6 de B | PB5 de A |

**Conclusiones:**

- En la placa A, el cable está en **PB5**, en el header **P2** (derecha), en vez de PA5, en el header **P1** (izquierda). Los dos ocupan la misma posición en su header (fila 6, a la izquierda), así que es fácil confundirlos.
- El cable de vuelta, PA5 de B → PA6 de A, **no hace contacto**. Hay que revisar el resistor y las puntas de ese cable.
- Las dos placas manejan bien sus pines: cada PA5 se lee en alto en su propia placa.

**Prueba 3, con el cable de A movido de PB5 a PA5.** Se repitió la prueba 1 sin volver a flashear:

| Sentido | Resultado |
|---|---|
| A → B (PA5 de A → PA6 de B) | ✅ B cuenta un *spike* por segundo, igual que los que emite A (23 recibidos a los pocos segundos de mover el cable) |
| B → A (PA5 de B → PA6 de A) | ❌ A sigue en 0 recibidos |

**Prueba 4, con el cable de vuelta revisado por el usuario.** Se repitió la prueba 1 sin volver a flashear:

| Sentido | Resultado |
|---|---|
| A → B | ✅ B suma un recibido por segundo |
| B → A | ✅ A también suma un recibido por segundo (553 recibidos a los ~9 min de arreglar el cable) |

En 7 lecturas seguidas, cada placa sumó exactamente un recibido por cada *spike* de la otra, sin dobles ni falsos. **La conexión en los dos sentidos funciona.** El cableado quedó anotado en `docs/hardware.md`.

Cada cable lleva su propio resistor en serie, como pide la guía: los dos son de 1,2 kΩ (café-rojo-rojo-rojo).
