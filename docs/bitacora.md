# Bitácora

Registro cronológico de la investigación del computador neuromórfico. La entrada más reciente va al final.
Las fuentes se citan con su ID de [referencias.md](referencias.md), por ejemplo [R1, pág. 6].
Cuando un paso cambia según el sistema, se separa en **🐧 Omarchy** y **🪟 Windows**, y se indica si se verificó.

---

## 2026-09-25/26 — Instalación de MounRiver Studio II y primer blink

**Objetivo:** instalar MRS2 y el toolchain RISC-V con yay, dejar el WCH-LinkE reconocido por udev, y compilar y flashear un blink en la CH32V203K8T6-EVT. Todo en un workspace separado de Arduino/ESP32.

### Pasos
1. **Revisión inicial.** yay v13.0.1 ya instalado, sin paquetes previos de MounRiver, sin `lsusb`, y el usuario no estaba en el grupo `uucp`.
2. **Revisión de los PKGBUILD** (`yay -G`) [R8, R9]. Los dos usan el mismo dummy vacío de IPFS (`QmbFMke1KX…`, sha256 `e3b0c442…`). El trick está también en `mounriverstudio-bin`, no solo en el toolchain.
3. **IPFS respondió 429** [R10]. Se clonaron los repos en `~/.cache/yay/` y se creó el archivo vacío en ambos (ver [linux-omarchy.md §2](instalacion/linux-omarchy.md#2-particularidad-de-los-pkgbuild-dummy-en-ipfs)). Ya existía un intento previo fallido a las 23:17.
4. **Precompilación sin sudo** con `makepkg -d`, que descarga desde la API de MounRiver [R11], en la caché de yay: toolchain V240 (~392 MB) e IDE 2.5.0 (~638 MB). Ambos compilaron bien (exit 0).
5. **Instalación** por el usuario: `yay -S mounriverstudio-bin mounriver-studio-toolchain-riscv-gcc-bin usbutils`. Java: `jdk-openjdk`. yay terminó con código ≠ 0 al final, lo que cortó el `&& usermod …` encadenado, pero los paquetes quedaron instalados.
6. **udev** [L5]: `60-openocd-mrs2.rules` dejó `/dev/bus/usb/…` como `root:uucp rw-rw-rw-+` con ACL para el usuario. Se detectó el bug `=` vs `==` en `50-mrs2.rules` (sin impacto).
7. **Grupo `uucp`:** `sudo usermod -aG uucp $USER`. El primer intento se escribió como `! sudo …` en la terminal normal; en bash el `!` invierte el código de salida, por eso aparecía ✗ aunque funcionó.
8. **WCH-LinkE en modo ARM** (`1a86:8012`, LED azul). `openocd-mrs2-riscv` fallaba con `open failed`. OpenOCD no tiene un comando para cambiar el modo. **Solución:** abrir la carcasa y mantener ModeS mientras se conecta, con lo que pasó a `1a86:8010`, LED azul apagado, `mode:RV version 2.18`.
9. **Proyecto `Blink_CH32V203K8T`:** plantilla `CH32V203K8T.zip` del SDK de MRS2 [L1, L2] + `main.c` (PA0/PA1 alternados cada 500 ms, `printf` por USART1/PA9) + un `Makefile` con los flags de la plantilla (`-march=rv32imac -mabi=ilp32 -msave-restore -Os`, startup D6, nano/nosys specs).
   - `make` compiló sin warnings: text 8288 B, data 152 B, bss 2068 B.
   - `make flash` [L4] hizo erase de los sectores 0–63, luego programó y verificó (`Verified OK`).
10. **Los LEDs no parpadeaban:** los LEDs integrados no están cableados a GPIO, salen a los pines `LED1`/`LED2` del header P1. Se confirmó con el manual oficial [R1, pág. 6](https://static.chipdip.ru/lib/165/DOC045165119.pdf#page=6); coincide con [R6]. **Pendiente:** poner los jumpers LED1→PA0 y LED2→PA1.
11. **Repositorio git** creado con esta documentación, al principio en `~/Embedded/mounriver/`.
12. **Reorganización como proyecto `computador_neuromorfico`.** El repo pasó a `~/Embedded/mounriver/computador_neuromorfico/`, fuera de `workspace/`, para que otros proyectos no queden dentro de él. El firmware ahora vive en `firmware/`. `workspace/` queda libre para proyectos sin relación.
13. **Remoto en GitHub:** repositorio privado `P4ANCH0O/computador_neuromorfico` (vía `gh`, protocolo ssh).

### Pendientes
- [x] Poner los jumpers LED1→PA0 y LED2→PA1 y confirmar que parpadean (2026-09-26).
- [x] (Opcional) Conectar PA9 → RX del Link y ver el `printf` (2026-09-26).
- [ ] Probar abrir y compilar el proyecto desde la GUI de MounRiver Studio.

---

## 2026-09-26 — Documentación paralela Omarchy ↔ Windows

**Objetivo:** documentar cada paso para los dos sistemas. El trabajo se hace en Omarchy porque es el equipo disponible, pero todo debe poder repetirse en Windows.

### Cambios
1. `docs/instalacion.md` → `docs/instalacion/linux-omarchy.md`.
2. Nuevo `docs/instalacion/windows.md`, armado desde la documentación oficial [R5, R12]: instalador de MRS2, drivers, puerto COM, 3 formas de cambiar el modo del Link (IDE *Target Mode*, WCH-LinkUtility [R13], botón ModeS) [R12, pág. 2], compilación desde el IDE y desde Git Bash.
3. Nuevo `docs/instalacion/README.md`: tabla paso a paso 🐧/🪟 con el estado de cada paso (✅/⚠️/❌).
4. `Makefile` multiplataforma: con `OS=Windows_NT` usa el toolchain y el `openocd.exe` que trae MRS2 (variable `MRS_WCH`, que se puede cambiar).
   - 🐧 Verificado: `make` produce el mismo binario (8288 B).
   - 🪟 Simulado en Linux con `make OS=Windows_NT MRS_WCH=<ruta del IDE en Linux>`: compila igual, con la ruta con espacios `RISC-V Embedded GCC`. Falta probarlo en Windows real.
5. El manual del WCH-Link [R12, pág. 6] confirma el cableado SWDIO=PA13 / SWCLK=PA14.

### Pendientes
- [ ] 🪟 Probar `windows.md` en un PC con Windows y completar los `‹por confirmar›`: ruta de instalación, nombre del driver en el Administrador de dispositivos, y si MRS2 trae `make.exe`.
- [x] 🐧 Poner los jumpers LED1→PA0 y LED2→PA1 y confirmar que parpadean (ver la entrada siguiente).

---

## 2026-09-26 — Blink y printf verificados, registro fotográfico

### 🐧 Omarchy (verificado)
1. **Jumpers puestos:** LED1→PA0 y LED2→PA1 (cables morados). **LED1 y LED2 parpadean alternados** cada 500 ms.
2. **Cable PA9 → RX del WCH-LinkE** (blanco). Se leyó el puerto serie después de un reset por OpenOCD (`wlink_reset_resume`):
   ```
   SystemClk:96000000
   ChipID:20320510
   Blink example
   tick 1
   tick 0
   ...
   ```
   El reloj del sistema es de 96 MHz. El ChipID `0x20320510` coincide con el CH32V203K8T6. Esto confirma que funciona toda la cadena: compilar → flashear → ejecutar → USART.
3. **Fotos:** 3 en el README (`docs/img/`) y el resto en [`documentation_photos/`](../documentation_photos/). Se revisaron antes de subirlas: sin EXIF ni GPS, y sin datos sensibles.

### 🪟 Windows
- ⚠️ Sin verificar. El puerto serie sería `COMx` a 115200 (ver [windows.md §6](instalacion/windows.md#6-puerto-serie-printf)).

### Pendientes
- [ ] 🐧 Abrir, compilar y flashear el proyecto desde la GUI de MounRiver Studio.
- [ ] 🪟 Probar `windows.md` en un PC con Windows.
- [ ] Definir la primera etapa de la investigación del computador neuromórfico.

---

## 2026-09-26 — Incidente: edición web de referencias.md

- **Problema:** el commit `15a3315`, hecho desde la web de GitHub para mejorar R5, dejó 11 filas de `docs/referencias.md` cortadas con `[...]` (se pegó un texto truncado) y cambió `riscv-none-embed-gcc` por `riscv-none-embedded-gcc`, que no existe.
- **Solución:**
  1. `git revert` (`962af10`) para volver al contenido de `72ab7ee`, sin reescribir el historial ni forzar el push.
  2. Se volvió a aplicar solo la mejora de R5 (`576eb01`): `https://www.mounriver.com/`, sección *Downloads*, con un uso más detallado.
- **Recomendación:** para editar tablas largas en la web de GitHub, usa *Edit* sobre el archivo completo, no pegues texto copiado de una vista previa, y revisa *Preview changes* antes del commit. Antes de trabajar en local, haz `git pull`.
