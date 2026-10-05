# Hardware

## Placa: CH32V203K-R0-1v0 (EVT oficial WCH)

- MCU: **CH32V203K8T6**, LQFP32, RISC-V (QingKe V4B), 64 KB flash, 20 KB SRAM, `device id = 0x1b21abcd`
- Cristal externo Y1, interruptor de alimentación S2, botón RST S1, USB-A (P6) y USB-C (P7) en PA11/PA12
- **Relojes** (detalle en [conceptos/relojes-hsi-hse.md](conceptos/relojes-hsi-hse.md)):
  - **HSI**: RC interno de 8 MHz, calibrado de fábrica. Precisión de −1,0/+1,6 % entre 0 y 70 °C [R15, pág. 47]. Es el reloj con el que el chip **siempre arranca**.
    - **Medido en esta placa** (2026-10-02, temperatura ambiente, [`RelojHSI_CH32V203K8T`](../firmware/claude/RelojHSI_CH32V203K8T/README.md)): `HSICAL = 110` (0x6E). Con el trim de fábrica (16) va a **−0,55 %** (≈7,955 MHz). `HSITRIM` cubre de −4,05 % a +2,81 %, en pasos de ~17,7 kHz. Con el HSE encendido, el HSI se acelera +300 a +950 ppm, y en trim 18 se **engancha en fase** al cristal.
    - Este chip divide el HSE por **512** hacia el RTC (registro `0x40022030`, bits 27:24 = 0).
  - **LSI**: RC interno de ~40 kHz (de 25 a 60 kHz) [R15, pág. 47].
  - **HSE**: cristal Y1 en OSC_IN/OSC_OUT (PD0/PD1, pines 2 y 3 del LQFP32). Es de **8 MHz**, con C7 y C8 de **22 pF** a GND: así está en el esquemático oficial de la placa [L17, pág. 14]. También lo asume `HSE_VALUE` del SDK, y lo confirma `SystemClk:96000000` con la UART legible. Si no se usa el HSE, PD0/PD1 se pueden remapear como GPIO [R14, pág. 135–136].
  - **LSE**: **no disponible**. El encapsulado LQFP32 no tiene pines OSC32_IN/OUT ni VBAT [R15, pág. 23], y la placa no trae el cristal de 32,768 kHz [L17, pág. 14].
  - **MCO** (salida de reloj): PA8, en el header P1 [R15, pág. 25].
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
- Su receptor UART tolera un desajuste de baud de **−4,77 % a +6,15 %** (medido a 115200 con E3b, 2026-10-02).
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
