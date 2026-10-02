# RelojHSI_CH32V203K8T

Experimentos E1–E3 sobre el oscilador interno HSI del CH32V203K8T6, más dos pruebas agregadas al ver los resultados (E2b, E2c). La teoría y el análisis están en [docs/conceptos/relojes-hsi-hse.md](../../../docs/conceptos/relojes-hsi-hse.md) (pasos 10 y 11).

Basado en el EVT oficial de WCH `RCC/HSI_Calibration` (método de medición) y `RCC/MCO` (salida de reloj), paquete CH32V20xEVT 2026.07 [L13]. El esqueleto viene de la plantilla del SDK de MRS2 [L1].

## Qué hace

El sistema corre a **96 MHz desde el HSI** (`SYSCLK_FREQ_96MHz_HSI` en `User/system_ch32v20x.c`). Para medir el HSI usa el cristal como regla, sin cables:

- el **RTC** cuenta tics de HSE/128 o HSE/512 (este chip divide por 512 → 15 625 Hz);
- **TIM1**, que va con el HSI, interrumpe cada 500 ms "según el HSI";
- `f_HSI = 8 MHz × tics esperados / tics contados`.

| Fase | Qué mide | Duración |
|---|---|---|
| E1 | `HSICAL`, `HSITRIM`, `SWS`, `PLLSRC`, `PLLMUL`, `HSIPRE` | instantáneo |
| E2 | f_HSI para `HSITRIM` = 0…31 (la UART queda muda, LED1 avanza) y elige el más cercano a 8 MHz | ~35 s |
| E2b | f_HSI con el HSE apagado, encendido y apagado, usando el **LSI** como regla, en trims mejor−3…mejor+3 | ~95 s |
| E3 | Imprime con cada `HSITRIM`: ¿se rompe la UART? | ~3 s |
| E3b | Desajusta además el BRR de la UART hasta ±9 %, para encontrar el límite | ~3 s |
| E2c | Prueba de fase de 64 s contra el HSE en trims mejor−1, mejor y mejor+1 | ~3,5 min |
| Monitor | f_HSI con promedio de 8 s (LED2 late) | continuo |

MCO = HSI sale por **PA8**, por si quieres verlo con un osciloscopio.

## Cómo correrlo

| | 🐧 Omarchy / Arch | 🪟 Windows (Git Bash) |
|---|---|---|
| Compilar y flashear | `make flash` | `make flash` ⚠️ |
| Ver la salida | `picocom -b 115200 /dev/ttyACM0` | PuTTY en `COMx`, 115200 ⚠️ |

Cableado: el mismo de [docs/hardware.md](../../../docs/hardware.md) (SWD, PA9 → RX del WCH-LinkE, jumpers LED1→PA0 y LED2→PA1). No necesita cables extra.

También se abre en MRS2: el `.wvproj` y los metadatos son los del proyecto `manual/Blink_CH32V203K8T`, con el nombre cambiado a `RelojHSI_CH32V203K8T`.

## Resultados (2026-10-02, 4 corridas, placa del proyecto, temperatura ambiente)

- **E1:** `HSICAL = 110` (0x6E), `HSITRIM = 16`, `SWS = 2` (PLL), `PLLSRC = 0` (HSI), `PLLMUL = ×12`, `HSIPRE = 1`.
- **E2:** con el trim de fábrica, el HSI va a **−0,55 %** (≈7,955 MHz).
  - Rango de `HSITRIM`: **−4,05 % (trim 0) a +2,81 % (trim 31)**.
  - Paso promedio: **17,7 kHz** (el manual dice "unos 20 kHz"; el EVT usa 17 000). Los pasos no son uniformes: van de 10 a 26 kHz, y el patrón se repite entre corridas.
- **E2b:** con el HSE encendido, el HSI corre **+300 a +950 ppm** más rápido. Excepción: trim 19 (~0 ppm).
- **E2c:** en trim 18, el HSI quedó **enganchado en fase al cristal**: exactamente 1 000 000 tics en 64 s (0,00 ppm) y 0 ventanas repetidas. En trims 17 y 19 corre libre (−3594 y +1023 ppm).
- **E3:** la UART hacia el WCH-LinkE funcionó con **todos** los trims (−4,00 % a +2,82 %).
- **E3b:** el receptor del WCH-LinkE tolera de **−4,77 % a +6,15 %**. Se rompe a −4,99 % y a +6,42 %.

## Notas

- El EVT `HSI_Calibration` usa `TIM_Period = 10000`, que da 10 001 tics por ventana: un sesgo de 100 ppm en su medición. Aquí se usa `ARR = N − 1`.
- Por el enganche (E2b, E2c), **medir el HSI con el HSE encendido no da la frecuencia que tendría en un nodo sin cristal**. Cerca de 8 MHz, el valor medido está "tirado" hacia el cristal.
- [salida_2026-10-02.txt](salida_2026-10-02.txt): salida completa de la corrida 4.
