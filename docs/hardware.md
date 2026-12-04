# Hardware

## Placa: CH32V203K-R0-1v0 (EVT oficial WCH)

- MCU: **CH32V203K8T6**, LQFP32, RISC-V (QingKe V4B), 64 KB flash, 20 KB SRAM, `device id = 0x1b21abcd` (placa A; la placa B es `0x1a26abcd`, ver *Dos placas*)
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

### Dos placas (desde el 2026-10-06)

Dos placas iguales, cada una con su propio WCH-LinkE (firmware 2.18, modo RISC-V), conectadas al PC por un hub USB. Se identificaron leyendo el ID único del chip (`0x1FFFF7E8` [L10, pág. 600]) y `RCC_CTLR` a través de cada Link (ver [instalacion/linux.md §13](instalacion/linux.md#13-dos-wch-linke-conectados-a-la-vez)):

| Placa | WCH-LinkE (serie) | Puerto (Linux) | ID único del chip | `HSICAL` | HSI con el trim 16, contra su propio cristal (CLK v3, 2026-10-06) |
|---|---|---|---|---|---|
| **A** (la de todo el estudio del CLK) | `6A578F06EFF4` | `/dev/serial/by-id/usb-wch.cn_WCH-Link_6A578F06EFF4-if01` (hoy `ttyACM0`) | `1b21abcd 8338bc4a e339e339` | 110 (`0x6E`) | **−0,60 %** (7 951 982 Hz, 37 ventanas) |
| **B** (la nueva) | `77568F06FCF3` | `/dev/serial/by-id/usb-wch.cn_WCH-Link_77568F06FCF3-if01` (hoy `ttyACM1`) | `1a26abcd 823dbc4a e339e339` | 190 (`0xBE`) | **8 000 000 Hz exactos**: ventanas 7813/7812 alternadas sin repetirse en 18 s. 💡 Muy probablemente **enganchado** a su cristal, como el trim 18 de la placa A; sin comprobar |

- Para flashear una en particular: `make flash LINK=<serie>`.
- **Cableado actual (2026-12-03), las dos placas conectadas en los dos sentidos:**
  - **PA5 de A → PA6 de B** y **PA5 de B → PA6 de A**, los dos en el header P1.
  - **GND común** con un cable propio.
  - **Un resistor en serie en cada cable**, como pide la guía: los dos son café-rojo-rojo-rojo (**1,2 kΩ**, 2 %). Sirve cualquiera entre 1 y 2,2 kΩ.
  - Verificado con `claude/NEU_projects/NEU_CH32V203K8T_v1_comentado` en las dos placas: cada una cuenta un *spike* por segundo de la otra (ver `docs/pendiente_avance_2026-12-03.md`).
  - Si siguen los jumpers LED1 → PA0: ‹por confirmar›.
- **Antes (2026-10-06):** un jumper entre PA5 y PA6 de la placa A (el lazo de la etapa 1 de NEU), además del jumper LED1 → PA0. La placa B no tenía nada conectado.
- **Antes, el mismo día:** un cable directo del PA5 de la placa B al PA6 de la placa A, sin resistor y sin GND propio (el GND se compartía por el USB del hub). Para las etapas 4 a 6, la guía pide un resistor de 1 kΩ en serie y un GND común explícito.
- 💡 El HSI de la placa B **sin** cristal (como va a correr en NEU) no se puede medir con el cristal de la misma placa como regla, porque el cristal encendido lo engancha. Hace falta una regla que no lo perturbe: el LSI (como el CLK v6) o la otra placa (etapa 4 de NEU).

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
