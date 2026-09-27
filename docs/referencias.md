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

## Referencias locales (instaladas en el sistema)

| ID | Qué | Ruta | Usada para |
|---|---|---|---|
| L1 | Plantilla CH32V203K8T (NoneOS) | `/usr/share/MRS2/MRS-linux-x64/resources/app/resources/linux/components/WCH/SDK/default/RISC-V/CH32V203/NoneOS/CH32V203K8T.zip` | Base de `firmware/claude/Blink_CH32V203K8T` y `firmware/manual/Blink_CH32V203K8T` |
| L2 | Configuración de procesador CH32V203 | `…/SDK/default/RISC-V/CH32V203/NoneOS/CH32V203-targetProcessor.json` | Flags `-march`/`-mabi` del Makefile, toolchain por defecto GCC8 |
| L3 | SVD CH32V203 | `…/SDK/default/RISC-V/CH32V203/NoneOS/CH32V203xx.svd` | Mapa de registros (para depurar) |
| L4 | Config OpenOCD WCH RISC-V | `…/components/WCH/OpenOCD/OpenOCD/bin/wch-riscv.cfg` | `make flash` (driver `wlinke`, transporte `sdi`, flash bank `wch_riscv`) |
| L5 | Reglas udev | `/usr/lib/udev/rules.d/60-openocd-mrs2.rules`, `50-mrs2.rules` | Permisos del WCH-LinkE (`1a86:8010/8012`) |
| L6 | Copia local de R1 | `docs/CH32V20x-Evaluation-Board-Reference-EN.pdf` (no está en git) | Lectura offline |
| L7 | Copia local de R12 | `docs/WCH-LinkUserManual-V2.4.pdf` (no está en git) | Lectura offline |
| L8 | Manual de `picocom` (`man picocom`) | paquete `picocom` 3.1-3, repo `extra` | Confirmar las combinaciones para salir: `C-a C-x` sale y resetea el puerto, `C-a C-q` sale sin resetearlo |
| L9 | Manual de GNU Screen (`man screen`) | paquete `screen` 5.0.2-2, repo `extra` | Confirmar las combinaciones de una sesión serie: `C-a k` mata la ventana (cierra `screen` si es la única), `C-a d` la desengancha, `screen -r`/`screen -X quit` para reenganchar o terminarla desde afuera |

### Rutas útiles del sistema

| Qué | Ruta |
|---|---|
| IDE | `/usr/share/MRS2/MRS-linux-x64/` |
| SDK / plantillas | `/usr/share/MRS2/MRS-linux-x64/resources/app/resources/linux/components/WCH/SDK/default/RISC-V/` |
| OpenOCD WCH | `…/components/WCH/OpenOCD/OpenOCD/bin/` (wrapper: `openocd-mrs2-riscv`) |
| GCC8 (AUR) | `/opt/wch/mounriver-studio-toolchain-riscv-gcc/bin/riscv-none-embed-gcc` |
| GCC8/12/15 del IDE | `…/components/WCH/Toolchain/` |

---

## Investigación: computador neuromórfico

*(Aún vacía. Aquí van los papers, libros, datasheets y artículos que se vayan usando: modelos de neuronas, SNN, hardware neuromórfico, etc.)*

| ID | Referencia | Página / sección | Usada para | Fecha | Estado |
|---|---|---|---|---|---|
