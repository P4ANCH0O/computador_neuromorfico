# Referencias

Catálogo de las fuentes usadas en la investigación. Cada una tiene un ID (`R#`) para citarla desde la [bitácora](bitacora.md), por ejemplo "confirmado en [R1, pág. 6]".

**Convención:**
- Enlaza a la página o sección exacta cuando se pueda (`#page=N` en PDFs).
- Estado: ✅ consultada (se leyó y se usó) · 🔎 por revisar (identificada, aún no leída).
- Las referencias nuevas van al final de su sección con el siguiente ID libre. Los IDs no se reutilizan.

---

## Documentación oficial WCH

| ID | Referencia | Página / sección | Usada para | Fecha | Estado |
|---|---|---|---|---|---|
| R1 | [CH32V20x Evaluation Board Reference (EN), V1.3](https://static.chipdip.ru/lib/165/DOC045165119.pdf#page=6) | [pág. 6](https://static.chipdip.ru/lib/165/DOC045165119.pdf#page=6): placa **CH32V203K-R0** | Confirmar que LED1/LED2 salen a un "LED row pin" y no están conectados a GPIO. Recursos de la placa: USB en PA11/PA12, BOOT0, SWD | 2026-09-26 | ✅ |
| R2 | [CH32V20x Evaluation Board Reference, V1.4](http://5.imimg.com/data5/SELLER/Doc/2025/9/545982163/DG/FA/XW/21854127/ch32v203c6t6-development-board.pdf) | — | Versión más nueva de R1 (copia de un tercero) | 2026-09-26 | 🔎 |
| R3 | [Página del producto CH32V203 (WCH)](https://www.wch-ic.com/products/CH32V203.html) | Downloads | Datasheet, reference manual (RM), CH32V203EVT.ZIP (esquemáticos y ejemplos) | 2026-09-26 | 🔎 |
| R4 | [openwch/ch32v20x (GitHub)](https://github.com/openwch/ch32v20x) | `EVT/EXAM/` | Ejemplos oficiales. Se buscaron esquemáticos de la EVT y no están en el repo (solo los de demos de aplicación) | 2026-09-26 | ✅ |
| R5 | [MounRiver Studio (sitio oficial)](https://www.mounriver.com/) | Downloads | IDE MRS2 2.5.0, toolchain V240, SDK del CH32V203, OpenOCD; descargas y documentación técnica | 2026-09-26 | ✅ |
| R14 | [CH32FV2x_V3x Reference Manual (RM), V2.5 (EN)](https://www.wch-ic.com/downloads/CH32FV2x_V3xRM_PDF.html) (página de descarga; copia local L10) | pág. 24–25: modos de bajo consumo · pág. 30–40: cap. 3 RCC (árbol de reloj fig. 3-3, HSI/HSE, PLL, MCO, CSS) · pág. 41–48: `RCC_CTLR`, `RCC_CFGR0`, `RCC_INTR` · pág. 55–56: `RCC_BDCTLR.RTCSEL` (HSE/128 o /512 hacia el RTC según el lote) · pág. 135–136: OSC_IN/OSC_OUT como PD0/PD1 · pág. 247: timer, modo de reloj externo 2 · pág. 295: tolerancia de la USART (≥ 3 %) · pág. 618–619: `EXTEN_CTR.HSIPRE`. *Páginas del visor PDF; las impresas son 5 menos* | Explicar el HSI (calibración `HSICAL`/`HSITRIM`), el HSE, el PLL, la secuencia de cambio de reloj, el CSS, la vuelta a HSI al despertar de Stop, la MCO y la tolerancia UART ([conceptos/relojes-hsi-hse.md](conceptos/relojes-hsi-hse.md)) | 2026-10-02 | ✅ |
| R15 | [CH32V203DS0 Datasheet, V2.8 (EN)](https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2403141433_WCH-Jiangsu-Qin-Heng-CH32V203G6U6_C5142280.pdf) (copia de LCSC; la [página oficial](https://www.wch-ic.com/downloads/CH32V203DS0_PDF.html) es JavaScript y no se pudo descargar por CLI; copia local L11) | [pág. 11](https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2403141433_WCH-Jiangsu-Qin-Heng-CH32V203G6U6_C5142280.pdf#page=11) y [pág. 17](https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2403141433_WCH-Jiangsu-Qin-Heng-CH32V203G6U6_C5142280.pdf#page=17): fuentes de reloj · [pág. 23–25](https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2403141433_WCH-Jiangsu-Qin-Heng-CH32V203G6U6_C5142280.pdf#page=23): pines (sin LSE en LQFP32, PA0 = TIM2_ETR, PA8 = MCO) · [pág. 45–47](https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2403141433_WCH-Jiangsu-Qin-Heng-CH32V203G6U6_C5142280.pdf#page=45): tablas 4-9 a 4-14 (HSE, HSI, LSI) · [pág. 48](https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2403141433_WCH-Jiangsu-Qin-Heng-CH32V203G6U6_C5142280.pdf#page=48): tabla 4-15 PLL y 4-16 despertar. *Páginas del visor PDF* | Precisión del HSI (−1,0/+1,6 % de 0 a 70 °C; ±2,2 % de −40 a 85 °C), arranque (8 µs vs 2,5 ms), consumo, PLL y tiempos de despertar | 2026-10-02 | ✅ |
| R16 | [openwch/ch32v20x: `Datasheet/README.md`](https://github.com/openwch/ch32v20x/blob/main/Datasheet/README.md) | — | Nombres y URLs oficiales del RM, del datasheet (`CH32V20x_30xDS0`) y del manual del núcleo QingKe V4 | 2026-10-02 | ✅ |

## Comunidad

| ID | Referencia | Página / sección | Usada para | Fecha | Estado |
|---|---|---|---|---|---|
| R6 | [Zephyr: WCH CH32V203EVT](https://docs.zephyrproject.org/latest/boards/wch/ch32v203c8t6evt/doc/index.html) | Hardware / LEDs | Segunda confirmación: los LEDs de la EVT "are not connected by default and a jumper has to be installed" (visto en el extracto de búsqueda, falta leerla completa) | 2026-09-26 | 🔎 |
| R7 | [Notas CH32V203C8T6-EVT-R0 (gist, eeucalyptus)](https://gist.github.com/eeucalyptus/9fbb01195abe126a14aaaf1619096db1) | — | Notas de la EVT hermana (C8T6), incluido cómo usar los LEDs con jumper (visto en el extracto de búsqueda, falta leerla completa) | 2026-09-26 | 🔎 |

## Entorno (AUR / herramientas)

| ID | Referencia | Página / sección | Usada para | Fecha | Estado |
|---|---|---|---|---|---|
| R8 | [AUR: mounriverstudio-bin](https://aur.archlinux.org/packages/mounriverstudio-bin) | PKGBUILD 250-3 | Instalación del IDE; truco del dummy de IPFS; reglas udev | 2026-09-26 | ✅ |
| R9 | [AUR: mounriver-studio-toolchain-bin](https://aur.archlinux.org/pkgbase/mounriver-studio-toolchain-bin) | PKGBUILD 240-6 (split) | Toolchain GCC8 (`riscv-gcc-bin`), OpenOCD | 2026-09-26 | ✅ |
| R10 | [Dummy vacío en IPFS](https://ipfs.io/ipfs/QmbFMke1KXqnYyBBWxB74N4c5SBnJMVAiMNRcGu6x1AwQH) | sha256 `e3b0c442…b855` | Fuente declarada por R8/R9. Respondió HTTP 429, por eso se reemplazó por un archivo vacío local | 2026-09-26 | ✅ |
| R11 | API MounRiver: `api.mounriver.com/mountriver/api/version/fetchRecent2` y `fetchRecentOpenOcd` | — | La consultan los `prepare()` de R8/R9 para descargar el IDE y el toolchain | 2026-09-26 | ✅ |
| R12 | [WCH-Link User Manual, V2.4](https://www.olimex.com/Products/RISC-V/WCH/WCH-LinkE/resources/WCH-LinkUserManual.PDF) | [pág. 2](https://www.olimex.com/Products/RISC-V/WCH/WCH-LinkE/resources/WCH-LinkUserManual.PDF#page=2): cambio de modo · [pág. 3](https://www.olimex.com/Products/RISC-V/WCH/WCH-LinkE/resources/WCH-LinkUserManual.PDF#page=3): puerto serie/CDC · [pág. 6](https://www.olimex.com/Products/RISC-V/WCH/WCH-LinkE/resources/WCH-LinkUserManual.PDF#page=6): pines SWD por chip | 3 formas de cambiar el modo RISC-V/ARM (IDE, WCH-LinkUtility, ModeS). El LED azul está apagado en modo RISC-V. Driver CDC solo en Win7. SWDIO=PA13 y SWCLK=PA14 en CH32V20x | 2026-09-26 | ✅ |
| R13 | [WCH-LinkUtility (descarga, Windows)](https://www.wch.cn/downloads/WCH-LinkUtility_ZIP.html) | — | Herramienta de Windows para cambiar el modo del Link y actualizar su firmware (citada en R12) | 2026-09-26 | 🔎 |
| R20 | [The RISC-V Instruction Set Manual, Volume II: Privileged Architecture](https://github.com/riscv/riscv-isa-manual/releases) | Tabla de códigos de excepción de `mcause` | Interpretar `mcause` = 3 (*Breakpoint*) y `mepc` = 0x450 cuando el chip, corriendo solo, caía por el `c.ebreak` que quedó en la flash (paso 1c). El dato se usó de memoria; falta confirmarlo en la tabla | 2026-10-04 | 🔎 |
| R21 | [Debugging with GDB (manual oficial)](https://sourceware.org/gdb/current/onlinedocs/gdb.html/) | Comandos `hbreak`, `compare-sections`, `flushregs`, `disconnect`, `info line` y la variable `$_` | Guion `depurar_1c.gdb` del paso 1c. Los comandos se usaron de memoria y se comprobaron con el GDB 8.3 instalado, pero el manual no se leyó | 2026-10-04 | 🔎 |

## Referencias locales (instaladas en el sistema)

| ID | Qué | Ruta | Usada para |
|---|---|---|---|
| L1 | Plantilla CH32V203K8T (NoneOS) | `/usr/share/MRS2/MRS-linux-x64/resources/app/resources/linux/components/WCH/SDK/default/RISC-V/CH32V203/NoneOS/CH32V203K8T.zip` | Base de `firmware/claude/Blink_CH32V203K8T`, `firmware/manual/Blink_CH32V203K8T` y `firmware/manual/CLK_CH32V203K8T_v1a` (2026-10-03: el proyecto nuevo es idéntico a la plantilla; trae `#define SYSCLK_FREQ_96MHz_HSE` en la l. 25 de `User/system_ch32v20x.c`). En `Peripheral/inc/ch32v20x_dbgmcu.h` (l. 29) está `DBGMCU_TIM1_STOP`, que congela TIM1 cuando el depurador detiene la CPU |
| L2 | Configuración de procesador CH32V203 | `…/SDK/default/RISC-V/CH32V203/NoneOS/CH32V203-targetProcessor.json` | Flags `-march`/`-mabi` del Makefile, toolchain por defecto GCC8 |
| L3 | SVD CH32V203 | `…/SDK/default/RISC-V/CH32V203/NoneOS/CH32V203xx.svd` | Mapa de registros (para depurar) |
| L4 | Config OpenOCD WCH RISC-V | `…/components/WCH/OpenOCD/OpenOCD/bin/wch-riscv.cfg` | `make flash` (driver `wlinke`, transporte `sdi`, flash bank `wch_riscv`) |
| L5 | Reglas udev | `/usr/lib/udev/rules.d/60-openocd-mrs2.rules`, `50-mrs2.rules` | Permisos del WCH-LinkE (`1a86:8010/8012`) |
| L6 | Copia local de R1 | `docs/CH32V20x-Evaluation-Board-Reference-EN.pdf` (no está en git) | Lectura offline 2026-10-05, recopilatorio de relojes: pág. 6 (la placa CH32V203K-R0, sus partes numeradas). Tiene restricción de propietario: imprimir y extraer permitidos, armar el documento no |
| L7 | Copia local de R12 | `docs/WCH-LinkUserManual-V2.4.pdf` (no está en git) | Lectura offline |
| L8 | Manual de `picocom` (`man picocom`) | paquete `picocom` 3.1-3, repo `extra` | Confirmar las combinaciones para salir: `C-a C-x` sale y resetea el puerto, `C-a C-q` sale sin resetearlo |
| L9 | Manual de GNU Screen (`man screen`) | paquete `screen` 5.0.2-2, repo `extra` | Confirmar las combinaciones de una sesión serie: `C-a k` mata la ventana (cierra `screen` si es la única), `C-a d` la desengancha, `screen -r`/`screen -X quit` para reenganchar o terminarla desde afuera |
| L10 | Copia local de R14 | `docs/CH32FV2x_V3xRM-V2.5-EN.pdf` (no está en git; original en `~/Downloads/CH32FV2x_V3xRM.PDF`) | Lectura offline del RM (cap. 3 RCC y cap. 33 EXTEN). 2026-10-03: índice de páginas de la guía de estudio de `manual/CLK_CH32V203K8T_v1a` (árbol de relojes pág. 33; `RCC_CTLR` 41–42; `RCC_CFGR0` 43–45; `PWR_CTLR` 27; reset de respaldo 31; `RTCCLK` 38; `RCC_BDCTLR` 55; `RCC_RSTSCKR` 56; RTC 71–75; TIM1 211 y 238; USART 293–295 y 303; `EXTEN_CTR` 618–619). 2026-10-04, esquema lógico: Fig. 2-1 dominios de alimentación (pág. 22), RCC_APB2PCENR (53), RCC_APB1PCENR (54), RCC_RSTSCKR (56), Fig. 6-1 del RTC (71) y STK_CTLR (124) 2026-10-04, guía NEU: árbol de relojes (33), `RCC_APB2PCENR` (53), `RCC_APB1PCENR` (54–55), tabla 9-2 de vectores del D6 (88–89), EXTI (99–103), GPIO/AFIO (130–131, 133, 136, 145–147, 156) y TIM2–TIM3 (249–270, con la contradicción de `CC1S` entre las págs. 249, 250 y 266) 2026-10-05, recopilatorio de relojes: árbol de relojes (33), §3.3.2–3.3.6 (35–39; el §3.3.2 empieza al pie de la 35), `RCC_CTLR` (41–42), `RCC_CFGR0` (43–46: `HPRE`, `SWS` y `SW` están en la 46), `RCC_BDCTLR` (55–56), `RCC_RSTSCKR` con `LSION`/`LSIRDY` (56–57) y `EXTEN_CTR` (618–619) 2026-10-05, glosario de siglas: descripciones literales de los campos de `RCC_CTLR`, `RCC_CFGR0`, `RCC_BDCTLR`, `RCC_RSTSCKR`, `RCC_APBxPCENR` (40–57), `EXTEN_CTR` (618–619), RTC (72–73), `PWR_CTLR.DBP` (27–28), PFIC/NVIC/VTF (85), EXTI (101–103), GPIO/AFIO (145–157), TIM2–TIM4 (255–270), USART (294–295 y 303) y DBGMCU (622). Para el V20x_D6, `PLLMUL` va de ×2 a ×16, y 1111 = ×18 (pág. 44) |
| L11 | Copia local de R15 | `docs/CH32V203DS0-V2.8-EN.pdf` (no está en git) | Lectura offline del datasheet (tablas eléctricas de los osciladores). 2026-10-04, esquema lógico: tabla 2-1 de recursos, columna K8 (pág. 6), Fig. 2-1 diagrama de bloques (9), Fig. 2-3 árbol de relojes del CH32V203 (12), pinout del K8T6 (21) y tabla de pines (23 y 25) 2026-10-04, guía NEU: tabla 3-1-1 de pines, PA0–PA7 del LQFP32 y `TIM3_CH1` en PA6 (23–24), y la precisión del HSI (47) 2026-10-05, recopilatorio de relojes: diagrama de bloques (9), pinout (21), tabla de pines (23), HSE con cristal y Fig. 4-5 (46), HSI y LSI (47) 2026-10-05, glosario de siglas: §2.5.8 PFIC (16), PA9/PA10 = USART1_TX/RX (25) y la regla de nombres de la serie, que decodifica CH32V203K8T6 (64) |
| L12 | Código de arranque y reloj del proyecto EXTI (viene de la plantilla L1) | `firmware/manual/EXTI_CH32V203K8T/Startup/startup_ch32v20x_D6.S` (l. 249 `jal SystemInit`), `User/system_ch32v20x.c` (`SystemInit`, `SetSysClockTo96_HSE`, `SetSysClockTo96_HSI`, `SystemCoreClockUpdate`), `Peripheral/inc/ch32v20x.h` (`HSE_VALUE`, `HSI_VALUE`, `HSE_STARTUP_TIMEOUT`) | Seguir la secuencia real de reloj desde el reset hasta `main()` |
| L13 | Paquete EVT de WCH `CH32V20xEVT.ZIP` (versión 2026.07, igual a `EVT/EXAM/` de R4) | `~/Downloads/CH32V20xEVT/EVT/EXAM/RCC/HSI_Calibration/User/main.c` y `…/RCC/MCO/User/main.c` (no está en git) | Base de `firmware/claude/RelojHSI_CH32V203K8T`: medir el HSI con el RTC en HSE/128 y una ventana de TIM1, la detección de /128 o /512 por el registro `0x40022030` y MCO = HSI en PA8. Se detectó que su `TIM_Period = 10000` da 10 001 tics por ventana (sesgo de 100 ppm) 2026-10-04, guía NEU: `EXTI/EXTI0/User/main.c` (`EXTI0_INT_INIT`, l. 34) y `ch32v20x_it.c` (l. 16 y 54), y `TIM/Input_Capture/User/main.c` (`Input_Capture_Init`, l. 36, con `TIM_PWMIConfig` y modo reset) y `ch32v20x_it.c` (l. 54), como ejemplos para comparar en las etapas 1 y 2 |
| L14 | Archivos de la aplicación MounRiver Studio II | `/usr/share/MRS2/MRS-linux-x64/resources/app/product.json` (`nameLong: MounRiver Studio 2`, base VS Code 1.80) y `…/resources/app/node_modules.asar.unpacked/node-pty` | Saber que MRS2 es un derivado de VS Code con terminal integrada (oculta en los menús, accesible con `Ctrl+Shift+P`) |
| L15 | Información de paquetes de Arch (`pacman -Si`, 2026-10-03) | `pulseview` 0.4.2-21, `sigrok-cli` 0.7.2-3, `iverilog` 13.0-1, `gtkwave` 3.3.128-1, `verilator` 5.052-1, todos en el repo `extra` | Evaluar herramientas para ver relojes en el tiempo: analizador lógico (PulseView) y simulación HDL (descartada) |
| L16 | Bitácora automática de la sesión del 2026-10-03, de 22:41 a 23:35 (herramienta `bitacora` del usuario, a partir de ActivityWatch, del historial de la terminal, de git y del navegador) | `/home/fjmm/Projects/bitacora/sesiones/2026-10/2026-10-03_2241-2335.md` (no está en git) | Horario, tiempo activo, distribución del tiempo, ventanas consultadas y nota del usuario en [bitacoras_de_sesiones_/README.md](bitacoras_de_sesiones_/README.md). Se corrigieron dos afirmaciones generadas: decía "investigación completada" (falta el paso 1b) y sugería validar por simulación (descartada) |
| L17 | Esquemáticos de las placas EVT de WCH, `CH32V20xSCH.pdf` (Altium, 16 págs.; paquete EVT de L13) | `~/Downloads/CH32V20xEVT/EVT/PUB/CH32V20xSCH.pdf` (no está en git) | 2026-10-05: pág. 14 (la 15 es idéntica), placa CH32x203K. Bloques POWER (U1 6219P33M, F1 500 mA, S2), LED (R2/R3 1 kΩ), USB, MCU (U2 CH32V203K), **XTAL: Y1 = 8 MHz con C7 y C8 de 22 pF a PD0/PD1**, RST (S1, C11 0,1 µF, R4 sin montar) y los headers P1/P2. Confirma que la placa no tiene cristal de 32,768 kHz. Página 3 del recopilatorio de relojes |

### Rutas útiles del sistema

| Qué | Ruta |
|---|---|
| IDE | `/usr/share/MRS2/MRS-linux-x64/` |
| SDK / plantillas | `/usr/share/MRS2/MRS-linux-x64/resources/app/resources/linux/components/WCH/SDK/default/RISC-V/` |
| OpenOCD WCH | `…/components/WCH/OpenOCD/OpenOCD/bin/` (wrapper: `openocd-mrs2-riscv`) |
| GCC8 (AUR) | `/opt/wch/mounriver-studio-toolchain-riscv-gcc/bin/riscv-none-embed-gcc` |
| GDB 8.3 (AUR) | `/opt/wch/mounriver-studio-toolchain-riscv-gcc/bin/riscv-none-embed-gdb` |
| GCC8/12/15 del IDE | `…/components/WCH/Toolchain/` |

---

## Investigación: computador neuromórfico

*(Aquí van los papers, libros, datasheets y artículos que se vayan usando: modelos de neuronas, SNN, hardware neuromórfico, etc.)*

| ID | Referencia | Página / sección | Usada para | Fecha | Estado |
|---|---|---|---|---|---|
| R17 | [Furber et al., "The SpiNNaker Project", *Proc. IEEE* 102(5), 2014, pp. 652–665](https://apt.cs.manchester.ac.uk/apt/publications/papers/SFurber_ProcIEEE14.php) (DOI 10.1109/JPROC.2014.2304638) | — | Ejemplo de sistema neuromórfico **GALS** (islas síncronas con su propio reloj, comunicadas por una red asíncrona de paquetes). Solo se vio el resumen en una búsqueda; falta leerlo | 2026-10-02 | 🔎 |
| R18 | [Mirollo y Strogatz, "Synchronization of pulse-coupled biological oscillators", *SIAM J. Appl. Math.* 50(6), 1990, pp. 1645–1662](https://www.iasi.cnr.it/~vbonifaci/semcn/Mirollo1990.pdf) | — | Modelo de osciladores integrate-and-fire acoplados por pulsos que se sincronizan (luciérnagas): idea para sincronizar nodos por *spikes* ajustando `HSITRIM`. Solo se vio el resumen en una búsqueda; falta leerlo. 2026-10-04: el PDF enlazado es un escaneo sin capa de texto, así que no se pudo leer por CLI. Se cita en la etapa 6 de la guía NEU como "por revisar" | 2026-10-02 | 🔎 |
| R19 | [schemdraw (GitHub, licencia MIT)](https://github.com/cdelker/schemdraw) · [documentación web](https://schemdraw.readthedocs.io) | Docstrings y firmas de la versión 0.23 instalada, leídos con `help()`/`inspect`: `logic.TimingDiagram` (WaveJSON), `logic.BitField`, `Segment`, `SegmentPoly`, `SegmentText`. El sitio web no se leyó | Herramienta para dibujar el esquema lógico de `docs/esquema_logico/` | 2026-10-04 | ✅ docstrings · 🔎 web |
| R22 | [Gerstner, Kistler, Naud y Paninski, *Neuronal Dynamics*, Cambridge University Press, 2014 (versión web)](https://neuronaldynamics.epfl.ch/online/Ch1.S3.html) | [§1.3 *Integrate-And-Fire Models*](https://neuronaldynamics.epfl.ch/online/Ch1.S3.html): ecs. 1.5 (τ_m du/dt = −(u − u_rest) + R I), 1.6 (decaimiento exponencial con τ_m), 1.12 (umbral ϑ) y 1.13 (reset a u_r) | Modelo de la neurona LIF de la etapa 3 de la guía NEU (`firmware/manual/NEU_projects/GUIA.md`) | 2026-10-04 | ✅ §1.3 |
