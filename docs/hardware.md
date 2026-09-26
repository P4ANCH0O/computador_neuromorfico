# Hardware

## Placa: CH32V203K-R0-1v0 (EVT oficial WCH)

- MCU: **CH32V203K8T6**, LQFP32, RISC-V (QingKe V4B), 64 KB flash, 20 KB SRAM, `device id = 0x1b21abcd`
- Cristal externo Y1, interruptor de alimentación S2, botón RST S1, USB-A (P6) y USB-C (P7) en PA11/PA12
- Plantilla de MRS2: `CH32V203K8T.zip`, startup `startup_ch32v20x_D6.S`, toolchain por defecto GCC8

### LEDs integrados: NO están conectados a ningún GPIO

LED1 y LED2 (con sus resistencias R2/R3) salen a los pines **`LED1`** y **`LED2`** del header P1. Para usarlos hay que poner **cables jumper** hacia el GPIO que elijas. Lo confirma el manual oficial ("LED row pin: The row pin connects to the I/O of the main control MCU to control the LED", pág. 6); ver [referencias.md](referencias.md).

### Header P1 (izquierda, 2×9)

| Izq. | Der. |
|---|---|
| LED1 | LED2 |
| GND | GND |
| PA0 | NRST |
| PA1 | PA2 |
| PA3 | PA4 |
| PA5 | PA6 |
| PA7 | PB0 |
| PB1 | PA8 |
| 3V3 | VDDA |

### Header P2 (derecha, 2×9)

| Izq. | Der. |
|---|---|
| 3V3 | 3V3 |
| GND | GND |
| BOOT0 | PA13 (SWDIO) |
| PB8 | PA14 (SWCLK) |
| PB7 | PB6 |
| PB5 | PB4 |
| PB3 | PA15 |
| PA12 | PA11 |
| PA10 | PA9 |

(Transcrito de la serigrafía; confirmar con el esquemático si hay dudas.)

## Programador: WCH-LinkE R0-1v3

- Firmware 2.18. Debe estar en **modo RISC-V** (`1a86:8010`); ver [instalación](instalacion/README.md) (paso 5, cómo hacerlo en cada sistema) [R12, pág. 2].
- Expone un puerto serie USB-CDC conectado a sus pines RX/TX: 🐧 `/dev/ttyACM0` · 🪟 `COMx`.
- SWDIO = PA13 y SWCLK = PA14 para CH32V20x, confirmado en [R12, pág. 6].

## Cableado actual

| WCH-LinkE | Placa | Función |
|---|---|---|
| SWDIO | PA13 | depuración/programación |
| SWCLK | PA14 | depuración/programación |
| GND | GND | |
| 3V3 | 3V3 | alimentación (USB-C de la placa desconectado) |
| RX | PA9 | USART1_TX → `printf` a 115200 (verificado 2026-09-26) |

| Jumper en la placa | Uso |
|---|---|
| LED1 → PA0 | blink (verificado 2026-09-26) |
| LED2 → PA1 | blink (verificado 2026-09-26) |

Fotos del montaje: [documentation_photos/](../documentation_photos/).
