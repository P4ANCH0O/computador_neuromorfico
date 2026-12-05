# Bitácora

Registro cronológico de la investigación del computador neuromórfico. La entrada más reciente va al final.
Las fuentes se citan con su ID de [referencias.md](referencias.md), por ejemplo [R1, pág. 6].
Cuando un paso cambia según el sistema, se separa en **🐧 Linux** y **🪟 Windows**, y se indica si se verificó.

---

## 2026-09-25/26 — Instalación de MounRiver Studio II y primer blink

**Objetivo:** instalar MRS2 y el toolchain RISC-V con yay, dejar el WCH-LinkE reconocido por udev, y compilar y flashear un blink en la CH32V203K8T6-EVT. Todo en un workspace separado de Arduino/ESP32.

### Pasos
1. **Revisión inicial.** yay v13.0.1 ya instalado, sin paquetes previos de MounRiver, sin `lsusb`, y el usuario no estaba en el grupo `uucp`.
2. **Revisión de los PKGBUILD** (`yay -G`) [R8, R9]. Los dos usan el mismo dummy vacío de IPFS (`QmbFMke1KX…`, sha256 `e3b0c442…`). El trick está también en `mounriverstudio-bin`, no solo en el toolchain.
3. **IPFS respondió 429** [R10]. Se clonaron los repos en `~/.cache/yay/` y se creó el archivo vacío en ambos (ver [linux.md §2](instalacion/linux.md#2-particularidad-de-los-pkgbuild-dummy-en-ipfs)). Ya existía un intento previo fallido a las 23:17.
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

## 2026-09-26 — Documentación paralela Linux ↔ Windows

**Objetivo:** documentar cada paso para los dos sistemas. El trabajo se hace en Linux porque es el equipo disponible, pero todo debe poder repetirse en Windows.

### Cambios
1. `docs/instalacion.md` → `docs/instalacion/linux.md`.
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

### 🐧 Linux (verificado)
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

---

## 2026-09-27 — Separación `manual/` vs `claude/` en `firmware/`

**Objetivo:** el usuario quiere, de ahora en adelante, escribir su propio firmware desde cero (razonando antes de programar, con Claude como apoyo para explicar/revisar, no para escribir el código) y guardar esas versiones separadas de las que arma Claude. Motivo concreto: al abrir en MRS2 el proyecto Blink que había armado Claude, no pudo revisar la configuración de flash, así que rehizo el blink a mano desde la plantilla del SDK para entender mejor cada paso.

### Cambios
1. **Nueva convención de repo** (actualizada en `CLAUDE.md`): `firmware/<autor>/<Etapa>_<MCU>/`, con `<autor>` = `manual` (código del usuario; Claude no lo edita salvo que se le pida) o `claude` (código armado por Claude).
2. `firmware/Blink_CH32V203K8T/` → `firmware/claude/Blink_CH32V203K8T/` (`git mv`, conserva el historial).
3. Nuevo `firmware/manual/Blink_CH32V203K8T/`: copiado desde `~/mounriver-studio-projects/Maunual_Blink_CH32V203K8T_MRS2/` (proyecto hecho a mano por el usuario desde la plantilla `CH32V203K8T.zip` [L1]). Se copiaron solo `.cproject .project .template .launch Core/ Debug/ Ld/ Peripheral/ Startup/ User/` — nunca `obj/`, `.mrs/` ni `*.wvproj` (estado de build/IDE local). Se agregó el mismo `Makefile` multiplataforma que usa `firmware/claude/Blink_CH32V203K8T`.
4. **Corregido el nombre interno del proyecto Eclipse/MRS2** en el `.project`/`.cproject`/`.launch` copiados: tenían `Maunual_Blink_CH32V203K8T_MRS2` (nombre del proyecto original en el workspace del usuario), lo que iba a chocar con el otro proyecto si se abren los dos a la vez en MRS2, y el `.launch` apuntaba a un `.elf` que el `Makefile` no genera (`obj/Maunual_Blink_CH32V203K8T_MRS2.elf` en vez de `obj/CH32V203K8T6.elf`, que es el nombre real que produce el `Makefile`). Se renombró a `Blink_CH32V203K8T_manual` y se corrigió la ruta del `.elf` en el `.launch`. Sigue pendiente probar el *Debug* desde la GUI de MRS2 (nunca se probó tampoco con la versión de Claude).
5. Actualizadas las rutas en `README.md`, `docs/instalacion/windows.md` y `docs/referencias.md` (L1).
6. `make` compiló los dos proyectos sin warnings: `firmware/claude/Blink_CH32V203K8T` da 8288 B de `text` (igual que antes), `firmware/manual/Blink_CH32V203K8T` da 6356 B — el usuario debería revisar por qué su versión pesa menos (posible diferencia en cómo llama a `USART_Printf_Init`/`Delay_Init` u otras funciones de `debug.c`).

### Nota (no corregida, solo detectada)
- `firmware/manual/Blink_CH32V203K8T/User/main.c` tiene comentarios con tildes guardados en Latin-1/ISO-8859-1 en vez de UTF-8 (se ven como `librer��a` en vez de `librería` en herramientas que asumen UTF-8, aunque en el propio editor del usuario probablemente se vean bien). No se tocó el contenido porque es código del usuario. Si molesta, configurar el editor de MRS2/VS Code para guardar en UTF-8.

### Pendientes
- [ ] Revisar por qué `firmware/manual/Blink_CH32V203K8T` compila más chico que `firmware/claude/Blink_CH32V203K8T`.
- [ ] Probar abrir y compilar/debuggear ambos proyectos desde la GUI de MounRiver Studio (pendiente de hace rato).
- [ ] Guardar `User/main.c` del proyecto manual en UTF-8 si el usuario quiere evitar el problema de encoding.

### Corrección: el `.wvproj` sí había que copiarlo

Al explicarle al usuario por qué se excluyen `obj/`, `.mrs/` y `.wvproj` al copiar un proyecto MRS2 al repo, se abrió el contenido real de cada uno en vez de asumir:
- `obj/` y `.mrs/` sí correspondía excluirlos: `obj/` se regenera con `make` y sus `.d` traen rutas absolutas de la carpeta vieja (`/home/fjmm/mounriver-studio-projects/...`); `.mrs/` es sesión/estado local del IDE (`.mrs-workspace` también con la ruta absoluta vieja).
- **`*.wvproj` no correspondía excluirlo.** Es el descriptor propio de MRS2 (distinto de `.cproject`/`.project`, que son del motor Eclipse/CDT de abajo) y contiene la sección `flashConfig` (MCU, dirección `0x08000000`, erase/program/verify/reset, `disablecodeprotect`, etc.) — exactamente el panel *Flash Configuration* que el usuario no pudo revisar en el proyecto que había armado Claude. Se confirmó que el `.zip` de la plantilla del SDK (`CH32V203K8T.zip`, [L1]) **no incluye `.wvproj`**: MRS2 lo genera solo cuando el proyecto se crea/abre pasando por su asistente. El proyecto de Claude se armó descomprimiendo la plantilla directamente, sin pasar por el asistente, así que nunca tuvo ese archivo — por eso no había nada que revisar.
- **Corregido:** se copió `Maunual_Blink_CH32V203K8T_MRS2.wvproj` a `firmware/manual/Blink_CH32V203K8T/Blink_CH32V203K8T_manual.wvproj`, con `projectName`, `target_path` y `reserve.PROGRAM_NAME`/`reserve.PROJECT_ATTR` corregidos al nombre nuevo y al artefacto real del `Makefile` (`obj/CH32V203K8T6.elf`/`.hex`). Se actualizó `CLAUDE.md` con la instrucción correcta.
- `firmware/claude/Blink_CH32V203K8T` sigue sin `.wvproj` (nunca pasó por el asistente de MRS2, así que no hay uno "real" para copiar). Si el usuario quiere que ese proyecto también tenga el panel de Flash Configuration, la opción más simple es abrirlo una vez en MRS2 vía *Import Project* para que el propio IDE lo genere.

---

## 2026-09-27 — Documentar el monitor de puerto serie (`picocom` / `screen`)

**Objetivo:** el usuario está usando `picocom` y `screen` para revisar por terminal la recepción de mensajes UART (`led on` / `led off`) y pidió documentarlo en paralelo para los dos sistemas.

### Cambios
1. **🐧 Linux** ([linux.md §7](instalacion/linux.md#7-monitor-de-puerto-serie-picocom--screen)): `picocom` y `screen` están en los repos oficiales (`extra`), no en AUR, así que se instalan con `sudo pacman -S picocom screen` (no `yay`). Se documentó cómo abrir cada uno sobre `/dev/ttyACM0` a 115200 baudios y cómo cerrarlos: `picocom` con `C-a C-x` (sale y resetea el puerto) o `C-a C-q` (sin resetear) [L8]; `screen` con `C-a k` (mata la ventana, cierra la sesión si es la única), `C-a d` (desengancha) y `screen -r`/`screen -X quit` para reenganchar o terminarla desde otra terminal [L9]. Las combinaciones se confirmaron leyendo `man picocom` y `man screen` en esta sesión, no de memoria.
2. **🪟 Windows** ([windows.md §7](instalacion/windows.md#7-monitor-de-puerto-serie-equivalente-a-picocom--screen)): `picocom`/`screen` no tienen instalador nativo para Windows. Se documentó que el equivalente es el mismo terminal serie ya descrito en el §6 (PuTTY, monitor del IDE de Arduino o de MounRiver Studio). No se inventó un reemplazo por MSYS2/Git for Windows sin fuente ni prueba: queda anotado como `‹por confirmar›`.
3. `docs/instalacion/README.md`: nueva fila 10 en la tabla de pasos y una fila en "Diferencias clave" para el monitor de puerto serie.
4. `docs/referencias.md`: `L8` (`man picocom`) y `L9` (`man screen`), ambas ✅ porque se leyeron en esta sesión para confirmar las teclas de salida, no solo porque aparecieron en una búsqueda.

### Pendientes
- [ ] 🪟 Confirmar en un PC con Windows real si conviene documentar `screen` vía MSYS2 como alternativa, con fuente oficial.

---

## 2026-09-27 — Corrección: `.template` con el nombre viejo rompía el flash desde MRS2

**Objetivo:** el usuario probó por primera vez *Build* (F7) y *Download/Flash* (F8) de `firmware/manual/Blink_CH32V203K8T` desde la GUI de MRS2. F7 compiló bien; F8 falló con `Error: Target File obj/Maunual_Blink_CH32V203K8T_MRS2.hex not found!`.

### Diagnóstico
- F7 (*Build*) no usa el `Makefile` del repo: usa el *managed build* interno de Eclipse/CDT (config del `.cproject`), que nombra el artefacto como `${ProjName}` → generó `obj/Blink_CH32V203K8T_manual.elf/.hex`. Esto se confirmó viendo el Output (`riscv-none-embed-size ... "Blink_CH32V203K8T_manual.elf"`) y el contenido real de `obj/`.
- F8 (*Download*) no lee ese nombre: lee el "Target Path" guardado en `.template`, que **seguía con el nombre original de antes de renombrar el proyecto** (`obj/Maunual_Blink_CH32V203K8T_MRS2.hex`, de cuando el proyecto vivía en `~/mounriver-studio-projects/Maunual_Blink_CH32V203K8T_MRS2/`). Ese archivo nunca existe en el proyecto renombrado, de ahí el error.
- Se detectó además que la corrección anterior (ver la entrada del 2026-09-27 sobre el `.wvproj`) había dejado `target_path`/`PROGRAM_NAME` apuntando a `obj/CH32V203K8T6.hex`/`.elf` — el nombre que usa el `Makefile`/CLI (`make`, `make flash`), **no** el que genera el build propio de la GUI. Coexisten ambos artefactos en `obj/` (`CH32V203K8T6.*` del `Makefile`, `Blink_CH32V203K8T_manual.*` del build de MRS2) porque son dos sistemas de build independientes sobre la misma carpeta.

### Corrección
Se actualizaron los tres archivos que guardan esa ruta para que apunten al artefacto real que produce el build de la GUI (`Blink_CH32V203K8T_manual`), no al del `Makefile`:
- `.template`: `Target Path=obj/Blink_CH32V203K8T_manual.hex`.
- `Blink_CH32V203K8T_manual.wvproj`: `flashConfig.target_path` y `reserve.PROGRAM_NAME` → `obj/Blink_CH32V203K8T_manual.hex`/`.elf`.
- `.launch`: `org.eclipse.cdt.launch.PROGRAM_NAME` → `obj/Blink_CH32V203K8T_manual.elf` (para que el *Debug* desde la GUI cargue el símbolo/imagen correctos, no solo el flash).

Se preservó el CRLF de `.template` (los otros dos ya estaban en LF antes de tocarlos, no se les cambió el final de línea).

### Lección
Al renombrar un proyecto de MRS2 copiado desde `~/mounriver-studio-projects/`, no basta con corregir `.project`/`.cproject`/`.launch`/`*.wvproj`: **`.template` también guarda una ruta de artefacto** (`Target Path=`) y hay que revisarlo. Además, el `Makefile` del repo y el *managed build* propio de MRS2 producen artefactos con **nombres distintos** en el mismo `obj/` (`CH32V203K8T6.*` vs `${ProjName}.*`); para que *Build*+*Download*+*Debug* desde la GUI funcionen entre sí, las rutas de `.template`/`.wvproj`/`.launch` deben apuntar al nombre que usa la GUI (`${ProjName}`), no al del `Makefile`.

### Pendientes
- [ ] 🐧 Probar F8 de nuevo con la corrección y confirmar `Verified OK`.
- [ ] Probar *Debug* desde la GUI (sigue pendiente de sesiones anteriores).
- [ ] Aplicar la misma revisión de `.template` si se corrige o renombra `firmware/claude/Blink_CH32V203K8T` en el futuro (hoy no tiene `.wvproj` ni pasó por el asistente de MRS2, así que no aplica todavía).

### Nota: trabajar directo desde el repo, sin carpeta intermedia
El usuario preguntó si genera error compilar/flashear/debuggear un proyecto MRS2 estando ubicado directamente dentro del repo git (en vez de en `~/mounriver-studio-projects/`). **No genera error:** el F7/F8 de esta misma entrada ya corrieron así, directo sobre `firmware/manual/Blink_CH32V203K8T/`; a MRS2 no le importa que la carpeta esté dentro de un repo git, solo necesita que `.project`/`.cproject`/`.template`/`.wvproj` tengan los nombres internos correctos (que es justo lo que se rompe si se copia un proyecto y no se corrigen todos esos archivos).

**Confirmado por el usuario:** el asistente "New Project" de MRS2 sí permite elegir la ubicación (`Location`) directamente dentro de `firmware/<autor>/<Etapa>_<MCU>/`. De ahora en adelante los proyectos nuevos se crean ahí directo, sin pasar por `~/mounriver-studio-projects/` ni por el paso de copiar/renombrar — el proyecto nace con el nombre y la ruta finales, así que no puede volver a pasar el bug del `Target Path` viejo de esta entrada. Se actualizó `CLAUDE.md` con esta forma de trabajo como la preferida (se deja igual documentado el método de copiar+renombrar, por si algún proyecto ya existente hay que traerlo al repo).

---

## 2026-10-02 — Relojes del CH32V203: oscilador interno (HSI) vs externo (HSE)

**Objetivo:** el usuario quiere entender a fondo el reloj del CH32V203K8T6, tomando como contexto el proyecto `firmware/manual/EXTI_CH32V203K8T/`. Preguntas: (1) si hay oscilador interno; (2) cómo se comporta y cómo se controla según el manual y el datasheet; (3) en qué se diferencia del reloj externo y por qué conviene el interno para comunicar varios MCUs en un computador neuromórfico.

### Qué se hizo
1. Se leyó el capítulo 3 (RCC) completo del manual de referencia [R14, pág. 30–63], más los modos de bajo consumo [R14, pág. 24–25], el `EXTEN_CTR` [R14, pág. 618–619], el remapeo de PD0/PD1 [R14, pág. 135–136] y la tolerancia de la USART [R14, pág. 295].
2. El datasheet CH32V203DS0 no se pudo bajar de wch-ic.com por CLI (la página es una SPA de JavaScript). Se usó la copia V2.8 en inglés de LCSC [R15]: tablas 4-9 a 4-16 de los osciladores, el PLL y el despertar [R15, pág. 45–48], y las tablas de pines [R15, pág. 23–25]. Las URLs oficiales se confirmaron en [R16].
3. Se siguió en el código real la secuencia desde el reset hasta `main()` [L12]: `startup_ch32v20x_D6.S` → `SystemInit()` → `SetSysClockTo96_HSE()`.
4. Se escribió la explicación paso a paso en [`docs/conceptos/relojes-hsi-hse.md`](conceptos/relojes-hsi-hse.md), separando lo que dice el fabricante (con cita), los principios generales y las interpretaciones propias.
5. Se agregaron los datos de reloj de la placa a `docs/hardware.md`, y R14–R18 y L10–L12 a `docs/referencias.md`. Copias locales de los PDF en `docs/` (ignoradas por git).

### Hallazgos principales
- **Sí hay oscilador interno, y son dos:** HSI de 8 MHz (RC calibrado de fábrica) y LSI de ~40 kHz (de 25 a 60 kHz). El chip **siempre arranca con el HSI** [R14, pág. 38 y 42; R15, pág. 47].
- **Precisión del HSI:** −1,0/+1,6 % entre 0 y 70 °C y ±2,2 % entre −40 y 85 °C. Arranca en 8 µs, contra 2,5 ms del cristal [R15, pág. 46–47]. Se calibra con `HSICAL[7:0]` (fábrica, solo lectura) más `HSITRIM[4:0]` (usuario, por defecto 16, ~20 kHz por paso) [R14, pág. 36 y 42].
- **Al despertar de Stop/Standby, el hardware fuerza el HSI** y apaga el HSE [R14, pág. 33 y 42]. Despertar de Stop toma ~23 µs [R15, pág. 48]. Es un argumento fuerte a favor del HSI en nodos dirigidos por eventos.
- **UART entre dos nodos con HSI:** la tolerancia del receptor es ≥ 3 % [R14, pág. 295], y el peor caso entre dos HSI es de 2,6 % (0–70 °C) a ~4,5 % (−40–85 °C). Funciona, pero al límite.
- **El K8T6 (LQFP32) no tiene LSE ni VBAT** [R15, pág. 23]. **MCO sale por PA8** [R15, pág. 25].
- **Cristal Y1 = 8 MHz**, deducido de `HSE_VALUE` y del `SystemClk:96000000` con UART legible. ‹por confirmar› la marca del cristal.
- En `SetSysClockTo96_HSE()`, si el HSE no arranca, el código **se queda en HSI a 8 MHz sin avisar** (el `else` está vacío). El `printf("SystemClk:…")` después de `SystemCoreClockUpdate()` sirve para detectarlo.

### Decisiones
- La razón para usar el HSI en el computador neuromórfico se documentó como **interpretación**, porque no viene de una fuente del proyecto. La idea: una red de MCUs con su propio HSI es un sistema GALS sin reloj global, como SpiNNaker [R17, 🔎]; los nodos despiertan rápido por eventos y no necesitan cristales. Además, la imprecisión (heterogeneidad, deriva, `HSITRIM`) puede usarse como recurso, por ejemplo para sincronizar nodos por pulsos al estilo Mirollo–Strogatz [R18, 🔎].
- Los experimentos E1–E4 quedaron **propuestos, no implementados**. Van en `firmware/manual/`, así que los escribe el usuario.

### Observaciones sobre el proyecto EXTI (no se tocó)
- `User/main.c` todavía es el ejemplo `printf` de la plantilla, sin código EXTI.
- `EXTI_CH32V203K8T.wvproj` está **vacío (0 bytes)** en el commit `bc68f10`. Si el panel *Flash Configuration* de MRS2 no carga, esta puede ser la causa.
- Le falta el `Makefile` multiplataforma que pide `CLAUDE.md`.

### Pendientes
- [ ] Confirmar la marca/frecuencia del cristal Y1 mirando la placa.
- [ ] Preguntar de dónde viene la idea de "abusar del reloj interno" (¿profesor? ¿paper?) y agregar esa fuente.
- [x] E1 y E2: hechos en `firmware/claude/RelojHSI_CH32V203K8T` con el método del EVT, sin jumper (ver la entrada siguiente).
- [x] E3: hecho, con E3b para encontrar el límite (ver la entrada siguiente).
- [ ] E4: dos nodos con *spikes* por EXTI (requiere una segunda placa).
- [ ] Leer R17 y R18.
- [ ] EXTI: revisar el `.wvproj` vacío y agregar el `Makefile`.

---

## 2026-10-02 — Proyecto `claude/RelojHSI_CH32V203K8T`: E1–E3 medidos y el HSI se engancha al cristal

**Objetivo:** el usuario pidió implementar los experimentos de la entrada anterior en `firmware/claude/` (proyectos que arma Claude), a partir de los EVT de WCH.

### Qué se hizo
1. **Base:** el EVT `RCC/HSI_Calibration` [L13] ya resuelve el problema de medir el HSI sin cables. El RTC cuenta el cristal (HSE/128 o /512) y TIM1, que va con el HSI, abre ventanas de tiempo. Se adoptó ese método en lugar de la propuesta original (MCO → jumper → TIM2_ETR), y se tomó MCO = HSI en PA8 del EVT `RCC/MCO`.
2. **Proyecto:** `firmware/claude/RelojHSI_CH32V203K8T/`, creado desde la plantilla del SDK [L1].
   - Metadatos de MRS2 (`.cproject`, `.project`, `.launch`, `.template`, `.wvproj`) copiados de `manual/Blink_CH32V203K8T`, con el nombre cambiado a `RelojHSI_CH32V203K8T` en los cinco archivos.
   - `Makefile` igual al de `claude/Blink_CH32V203K8T`.
   - `SYSCLK_FREQ_96MHz_HSI` en `system_ch32v20x.c`.
   - `main.c` nuevo, en CRLF como los archivos de WCH.
3. **Experimentos (los resultados están en el `README.md` del proyecto y en [conceptos/relojes-hsi-hse.md](conceptos/relojes-hsi-hse.md), pasos 10 y 11):**
   - **E1:** imprime el estado del reloj.
   - **E2:** barrido de `HSITRIM` de 0 a 31.
   - **E3:** UART con cada trim.
   - Al ver los resultados se agregaron **E3b** (desajustar el BRR para encontrar el límite de la UART), **E2b** (¿el HSE cambia al HSI?, usando el LSI como regla) y **E2c** (prueba de fase de 64 s).
4. **Verificación:** `make` sin advertencias (14,7 KB). `make flash` → `Verified OK`. Salida leída de `/dev/ttyACM0` con `stty` + `cat` en 4 corridas.

### Resultados principales
- `HSICAL = 110`. El HSI con el trim de fábrica va a **−0,55 %**. `HSITRIM` cubre de **−4,05 % a +2,81 %**, con un paso promedio de **17,7 kHz** (el manual dice "~20 kHz"). Los pasos no son uniformes (10–26 kHz) y el patrón es repetible.
- La UART hacia el WCH-LinkE funcionó con **todos** los trims. Con E3b, el receptor del Link tolera de **−4,77 % a +6,15 %**.
- **Hallazgo:** con el HSE encendido, el HSI se acelera **+300 a +950 ppm** (E2b). En trim 18 queda **enganchado en fase** al cristal (E2c): 1 000 000 tics exactos en 64 s y 0 ventanas repetidas, mientras que en trims 17 y 19 corre libre (−3594 y +1023 ppm).

### Problemas y cómo se resolvieron
- **Primera lectura del monitor falsa (−1,18 %):** esa ventana incluía el cambio de trim del final de E3. Se descarta la primera ventana.
- **Monitor siempre en "8 000 000 Hz exactos":** con HSE/512 y ventanas de 1 s la resolución era de 64 ppm. Se pasó a un promedio móvil de 8 s (8 ppm), pero seguía exacto. Eso llevó a sospechar del enganche y a diseñar E2b y E2c.
- **En E3 la UART nunca falló:** el rango de `HSITRIM` es menor que la tolerancia del receptor. Se agregó E3b.
- **El EVT tiene un detalle:** `TIM_Period = 10000` da 10 001 tics por ventana (sesgo de 100 ppm). Aquí se usa `ARR = N − 1`.

### Decisiones
- El método de E2 cambió (sin jumper). Se actualizó la guía de conceptos (paso 10) y se marcó lo medido (✅) frente a lo supuesto.
- La explicación del enganche (*injection locking* por acoplamiento en la alimentación o el sustrato) queda como **interpretación**: WCH no la documenta.
- Consecuencia práctica documentada: **calibrar el HSI con el HSE encendido sesga la medición** cerca de 8 MHz. En un nodo sin cristal, el trim 18 iría a ≈ −0,08 %.

### Pendientes
- [ ] 🪟 Probar `make flash` del proyecto en Windows (⚠️).
- [ ] Abrir `RelojHSI_CH32V203K8T` en MRS2 y confirmar que F7/F8 funcionan con el `.wvproj` adaptado.
- [ ] Medir el rango de enganche con más detalle. Con pasos de 2200 ppm no se puede barrer fino; una idea es variar la temperatura (dedo o aire tibio) en trim 18 y ver cuándo se suelta.
- [ ] Repetir E2 en caliente y en frío para ver la deriva térmica real.
- [ ] Medir la tolerancia del receptor de un **CH32** (lazo USART1 → USART2 con un BRR desajustado, requiere un jumper PA9 → PA3).
- [ ] E4 con una segunda placa: ¿dos CH32V203 conectados se enganchan entre sí?

---

## 2026-10-03 — Repaso de los relojes y proyecto `manual/CLK_CH32V203K8T_v1a` (paso 0)

**Objetivo:** entender qué hace `claude/RelojHSI_CH32V203K8T` y qué "perillas" mueve, y empezar un proyecto propio en `firmware/manual/` para reproducirlo paso a paso. En este proyecto el usuario escribe el código y Claude solo da instrucciones.

### Qué se hizo
1. **Repaso de RelojHSI.** Respecto de la plantilla [L1] solo cambian dos cosas: `SYSCLK_FREQ_96MHz_HSI` y un `main.c` nuevo.
   - Medición: TIM1, que va con el HSI, abre ventanas de 500 ms, y el RTC (HSE/512) cuenta tics del cristal durante cada ventana.
   - Perillas: `HSITRIM`, el `BRR` de la USART1, y el HSE encendido o apagado (con el LSI como regla).
2. **¿Se pueden ver los relojes paso a paso, como en una simulación de Vivado?** El usuario viene de SystemVerilog con Xilinx. Conclusión:
   - WCH no publica el RTL, y los osciladores son analógicos: ningún simulador digital reproduce el enganche HSI↔HSE.
   - Al detener la CPU con el depurador, los osciladores y el RTC siguen corriendo. TIM1 también, salvo que se active `DBGMCU_TIM1_STOP` [L1, `Peripheral/inc/ch32v20x_dbgmcu.h` l. 29]. Un breakpoint en la interrupción de TIM1 arruina la medición.
   - Equivalentes por nivel:
     - **Configuración:** depurador de MRS2 recorriendo `SetSysClockTo96_HSI()` y mirando los registros del RCC [L3].
     - **Señal real:** analizador lógico + PulseView [L15].
     - **Modelo:** Verilog simulado en Icarus + GTKWave [L15]. **El usuario lo descartó.**
3. **Proyecto `firmware/manual/CLK_CH32V203K8T_v1a/`**, creado por el usuario con el asistente de MRS2.
   - El primer intento (`CLK_CH32V203K8T6_v0`) quedó en `~/mounriver-studio-projects/` porque no se cambió *Location*. Se recreó como `_v1` con *Location* en `firmware/manual/`.
   - Revisión de Claude:
     - El nombre interno es el mismo en `.project`, `.template`, `.launch` y `.wvproj`, y ninguno apunta a la carpeta vieja.
     - `obj/` y `.mrs/` quedan ignorados, y el CRLF está intacto.
     - El código es idéntico a la plantilla [L1], con el reloj del sistema desde el HSE (`SYSCLK_FREQ_96MHz_HSE`).
   - F7 + F8 → `Verify Finished`. La placa imprimió `SystemClk:96000000`, `ChipID:20320510` y `This is printf example`.
4. **Terminal y monitor serie de MRS2:** documentados en [instalacion/linux.md §8](instalacion/linux.md) y en la fila 11 de [instalacion/README.md](instalacion/README.md). La fila 9 (compilar y flashear desde el IDE) pasa a ✅ en Linux.
5. **Guía de estudio del proyecto manual:** a pedido del usuario, que quiere seguir estudiando con este formato, se escribió [`firmware/manual/CLK_CH32V203K8T_v1a/README.md`](../firmware/manual/CLK_CH32V203K8T_v1a/README.md). Contiene:
   - el ciclo de estudio de cada paso: leer, predecir, escribir, flashear, verificar, comparar, responder, revisar con Claude y registrar;
   - una hoja de herramientas para Linux y Windows;
   - el mapa de pasos con su estado;
   - el paso 1 completo, y los pasos 2 a 6 resumidos, con las páginas del manual verificadas en [L10] (RTC: págs. 38, 55 y 71–75; `DBP`: pág. 27; TIM1: págs. 211 y 238; USART: págs. 293–295 y 303; LSI: pág. 56);
   - una sección *Mis notas* para que el usuario anote sus predicciones, mediciones y respuestas.
6. **Paso 1a.** A pedido explícito del usuario, Claude escribió `imprimir_registros_reloj()` en `User/main.c` del proyecto manual, con CRLF y comentarios ASCII. La función imprime `RCC_CTLR`, `RCC_CFGR0` y `EXTEN_CTR` en hex y campo por campo, con `(registro & MÁSCARA) >> posición`. `make` compila sin advertencias. Claude no leyó la placa, para no adelantarle los valores al usuario antes de su predicción. El usuario flasheó con F8 y pegó la salida del monitor de MRS2:
   - `RCC_CTLR = 0x03036e83`: `HSION=1`, `HSIRDY=1`, `HSITRIM=16`, `HSICAL=110`, `HSEON=1`, `HSERDY=1`, `PLLON=1`, `PLLRDY=1`.
   - `RCC_CFGR0 = 0x0029040a`: `SWS=2`, `PLLSRC=1`, `PLLMUL=10` (×12, [L10, pág. 44]). `EXTEN_CTR.HSIPRE=0`.
   - El valor de `RCC_CFGR0` es exactamente el OR de las macros que escribe `SetSysClockTo96_HSE()`: `RCC_SW_PLL | RCC_SWS_PLL | RCC_PPRE1_DIV2 | RCC_PLLSRC_HSE | RCC_PLLMULL12` (`ch32v20x.h`, l. 3904–3988).
   - Con el reloj en HSE, **el HSI sigue encendido**: `SystemInit()` lo enciende (l. 113 de `system_ch32v20x.c`) y nadie lo apaga.
   - Frente a la corrida con HSI de `claude/RelojHSI` (`0x03006e83` / `0x0528040a`, con MCO), solo cambian `HSEON`/`HSERDY` y `PLLSRC` (y `MCO`, que activaba aquel programa).
7. **`main.c` comentado línea por línea.** El usuario no entendía expresiones como `(unsigned)((ctlr & RCC_HSITRIM) >> 3)`, y pidió comentar cada línea.
   - El encabezado de `imprimir_registros_reloj()` explica la extracción de un campo en tres pasos, con el valor medido (`0x03036E83 & 0x000000F8 = 0x80`, `0x80 >> 3 = 16`).
   - Cada argumento lleva su máscara, sus bits y su rango. Las líneas de la plantilla quedaron explicadas (`NVIC_PriorityGroupConfig`, `SystemCoreClockUpdate`, `Delay_Init`, `USART_Printf_Init`, `DBGMCU_GetCHIPID`, `while(1)`), y el encabezado de WCH quedó intacto.
   - Se comprobó con `gcc -fpreprocessed` que, sin comentarios, el código es idéntico al del commit anterior. `make` compila sin advertencias.
   - **Dos correcciones de Claude:**
     - Había dicho que sin `(unsigned)` aparecen advertencias de formato. Con los flags del proyecto (`-Wunused -Wuninitialized`) no aparecen; solo con `-Wall` (`-Wformat`), porque en este compilador `uint32_t` es `long unsigned int`. Se corrigió el consejo del `README.md` del proyecto.
     - Había dicho que el mismo `ChipID` probaba que era el mismo chip. `DBGMCU_GetCHIPID()` identifica el modelo y la revisión (`CH32V203K8T-0x203205x0`, `ch32v20x_dbgmcu.c` l. 110), no cada chip.
8. **Repaso de la noche (22:41–23:35) y documento de la sesión.** El usuario no veía dónde entra cada bit en la Figura 3-3 ni para qué sirven `PLLON`/`PLLRDY`.
   - Se explicó la pareja ON (orden, RW) / RDY (aviso, RO). `PLLRDY` es el equivalente del `LOCKED` de un MMCM de Xilinx [L10, pág. 42].
   - Se explicó la diferencia entre campos de un bit y campos de varios bits: `SWS=2` es el valor del campo, no el bit 2.
   - Se armó un mapa de cada campo sobre la Figura 3-3 y la secuencia de `SetSysClockTo96_HSE()` que construye `0x03036E83` y `0x0029040A` desde el reset.
   - Se explicó por qué `PLL2ON`/`PLL3ON` no aplican: la nota *"Applied for … D8C"*. El chip es `CH32V20x_D6`.
   - A pedido del usuario, todo lo revisado durante el día quedó en [bitacoras_de_sesiones_/README.md](bitacoras_de_sesiones_/README.md), integrado con su bitácora automática [L16].
9. **`README.md` general actualizado.** Se agregaron:
   - una sección *Avance* con el estado de cada etapa;
   - la tabla *Compilar, flashear y ver la salida*, que incluye F7/F8, el monitor serie de MRS2 y `picocom`, y la nota de que los dos sistemas de build son independientes;
   - la sección *Cómo se estudian los proyectos `manual/`*, que incluye la regla *"Applied for…"* del manual;
   - el enlace a `docs/bitacoras_de_sesiones_/`.

### Problemas y cómo se resolvieron
- **Proyecto creado fuera del repo:** como todavía no tenía cambios, se recreó con *Location* en `firmware/manual/`. Era más simple que copiarlo y corregir el nombre en cinco archivos.
- **No se encontraba la terminal de MRS2:**
  - La barra de menús no tiene *Terminal* ni *View*, y el panel solo muestra *Problems*, *Output* y *Debug Console*.
  - ``Ctrl+Shift+` `` no hace nada con el teclado `latam`, y *Output* no es una terminal.
  - Claude primero dijo que el IDE traía la terminal visible y después que no la tenía. La paleta de comandos (`Ctrl+Shift+P`) mostró que existe pero está oculta [L14]: `open serial terminal` es el monitor serie (✅ verificado), y `Terminal: Create New Terminal` es un shell (sin probar).

### Decisiones
- El usuario eligió el nombre `CLK_CH32V203K8T_v1a`, que no sigue exactamente el formato `<Etapa>_<MCU>` de los otros proyectos manuales.
- Se descarta el modelo en Verilog.
- **El `Makefile` del repo no interfiere con MRS2.** F7 compila con el `.cproject` y genera su propio `obj/makefile` ("Automatically-generated file. Do not edit!", con rutas absolutas de este PC). F8 graba según el `.wvproj`. El `Makefile` de la raíz solo lo usan `make` y `make flash` desde la terminal: hace el mismo borrado, programación y verificación, y no mejora el flasheo. El usuario temía perder F8 si lo agregaba, pero `manual/Blink_CH32V203K8T` ya tenía las dos formas funcionando. El problema de Flash que recordaba del Blink de Claude fue la falta del `.wvproj` (entrada del 2026-09-27), no el `Makefile`. A pedido del usuario, Claude lo copió al proyecto.
- **Plan del proyecto manual:** una perilla por paso. El usuario escribe el código; Claude explica y revisa. La última columna indica dónde compararlo en `claude/RelojHSI_CH32V203K8T/User/main.c`:

| Paso | Perilla | Qué se debería ver | Para comparar |
|---|---|---|---|
| 0 | Ninguna (la plantilla) | `SystemClk:96000000` ✅ | — |
| 1 | Fuente del reloj del sistema (`SYSCLK_FREQ_96MHz_HSE` → `_HSI`), imprimiendo `RCC_CTLR` y `RCC_CFGR0` | `SWS=2`, `PLLSRC=0`, `HSITRIM=16` y el `HSICAL` del chip | `e1_estado()` |
| 2 | La regla: el RTC contando HSE/512 | Unos 15 700 tics por `Delay_Ms(1000)`, en lugar de 15 625 | `rtc_init()` |
| 3 | Ventana de 500 ms con la interrupción de TIM1 | Unos 7856 tics por ventana → f_HSI | `tim1_ventana_init()`, `hsi_hz()` |
| 4 | `HSITRIM` de 0 a 31 | Una tabla como la de E2 | `trim_ir_a()`, `e2_barrido()` |
| 5 | `BRR` de la USART1 | El límite de la UART | `e3b_brr()` |
| 6 | HSE encendido/apagado, con el LSI como regla | El enganche | `e2b_enganche()`, `e2c_fase()` |

### Pendientes
- [x] Paso 0, punto 5: `Makefile` copiado sin cambios desde `claude/Blink_CH32V203K8T` (lo hizo Claude a pedido del usuario). `make flash` → `Verified OK`. En `obj/` conviven `CH32V203K8T6.hex` (de `make`) y `CLK_CH32V203K8T_v1a.hex` (de F7).
- [x] Confirmar que F8 en MRS2 sigue funcionando con el `Makefile` agregado: confirmado en una captura del usuario (16:57, `Verify Finished`).
- [x] Paso 1 del plan: el 1a quedó en esta entrada, y el 1b en la siguiente (2026-10-04). El 1c, con el depurador, es opcional y está pendiente.
- [ ] Probar `Terminal: Create New Terminal`, `Open New External Terminal` y el guardado del log del monitor serie de MRS2.
- [ ] `‹por confirmar›` si el monitor serie de MRS2 pide la velocidad o usa 115200 por defecto.
- [ ] 🪟 Probar el monitor serie de MRS2 en Windows (⚠️).
- [ ] El usuario decide si borra `~/mounriver-studio-projects/CLK_CH32V203K8T6_v0/` (está fuera del repo).

---

## 2026-10-04 — Paso 1b: el reloj del sistema pasa al HSI (`manual/CLK_CH32V203K8T_v1b`)

**Objetivo:** mover la primera perilla del plan, la fuente del reloj del sistema, de HSE a HSI, y comparar los registros con los del paso 1a.

### Qué se hizo
1. **Proyecto nuevo:** el usuario creó `firmware/manual/CLK_CH32V203K8T_v1b/` con el asistente de MRS2, directamente en el repo, para conservar el 1a en `CLK_CH32V203K8T_v1a`.
   - Revisión de Claude: es la plantilla [L1] sin cambios, con el nombre interno `CLK_CH32V203K8T_v1b` en `.project`, `.template` y `.launch`, sin rutas viejas. El `.cproject` es igual al de `_v1` salvo el nombre.
2. **Cambios de Claude, a pedido explícito del usuario** ("modifícalo y avancemos"):
   - Copió `User/main.c` de `_v1` (el 1a comentado) y ajustó las notas al paso 1b.
   - En `User/system_ch32v20x.c`, comentó la l. 25 (`SYSCLK_FREQ_96MHz_HSE`) y descomentó la l. 32 (`SYSCLK_FREQ_96MHz_HSI`). Con `diff` se comprobó que, respecto de `_v1`, solo cambian esas dos líneas.
   - Copió el mismo `Makefile`.
   - CRLF intacto. `make` compila sin advertencias, y el binario es 16 bytes más chico que el del 1a, porque se compila `SetSysClockTo96_HSI()` en lugar de `SetSysClockTo96_HSE()`.
3. **Verificación:** con el puerto libre, Claude dejó `/dev/ttyACM0` escuchando y flasheó con `make flash` (`Verified OK`):

```
SystemClk:96000000
RCC_CTLR  = 0x03006e83
  HSION=1 HSIRDY=1 HSITRIM=16 HSICAL=110
  HSEON=0 HSERDY=0 PLLON=1 PLLRDY=1
RCC_CFGR0 = 0x0028040a
  SWS=2 (0=HSI 1=HSE 2=PLL)  PLLSRC=0 (0=HSI 1=HSE)  PLLMUL=10 (campo)
EXTEN_CTR.HSIPRE=1
```

### Resultados: qué cambió entre 1a (HSE) y 1b (HSI)

| | 1a (HSE) | 1b (HSI) | Diferencia |
|---|---|---|---|
| `RCC_CTLR` | `0x03036e83` | `0x03006e83` | `0x00030000`: `HSEON` y `HSERDY` pasan a 0 (el cristal queda apagado) |
| `RCC_CFGR0` | `0x0029040a` | `0x0028040a` | `0x00010000`: `PLLSRC` pasa a 0 (el PLL toma el HSI) |
| `EXTEN_CTR.HSIPRE` | 0 | 1 | El HSI entra al PLL sin dividir |
| `SystemClk` | 96000000 | 96000000 | No cambia: es un cálculo con constantes, no una medición |

- Coincide con lo que dio `claude/RelojHSI` con HSI (`0x03006e83`, y `0x0028040a` sin MCO).
- **Toda la perilla son 4 bits:** `HSEON`, `HSERDY`, `PLLSRC` y `HSIPRE`. Todo lo demás (PLL ×12, prescalers, `SW`/`SWS`, calibración del HSI) queda igual.

### Corrección: un `.wvproj` vacío no impide flashear
La entrada del 2026-10-02 sospechaba que el `.wvproj` vacío de `EXTI_CH32V203K8T` podía romper el panel *Flash Configuration*. Pero el `.wvproj` de `CLK_CH32V203K8T_v1a` ya tenía 0 bytes en el commit `2ab8c95`, y F8 funcionó (capturas de las 16:18 y 16:57 del 2026-10-03). El de `_v1b` también tiene 0 bytes. Con MRS2 2.5.0, un `.wvproj` vacío no impide flashear. El asistente lo crea así, y la configuración de flasheo se guarda en otro lugar (`‹por confirmar›` dónde).

### Renombre: `CLK_CH32V203K8T6_v1` → `CLK_CH32V203K8T_v1a`
A pedido del usuario, el proyecto del paso 1a se renombró para formar serie con `_v1b`. El usuario escribió "KT8K"; se interpretó como K8T, el nombre del chip y el formato de `_v1b`.
- **Antes de renombrar** se revisó el estado de MRS2 (`globalStorage/storage.json`). Sus ventanas abiertas eran `_v1b` y un `CLK_CH32V203K8T_v1c` nuevo, todavía sin versionar, que no se tocó. El proyecto viejo no estaba abierto, así que MRS2 no podía reescribirlo.
- **Qué se cambió:**
  - `git mv` de la carpeta, de `CLK_CH32V203K8T6_v1.launch` y del `.wvproj` (vacío, sin contenido que corregir).
  - El nombre interno, siguiendo el procedimiento de `CLAUDE.md`: `.project` (`<name>`), `.template` (`Target Path=obj/CLK_CH32V203K8T_v1a.hex`) y `.launch` (`PROGRAM_NAME`, `PROJECT_ATTR`, `MAPPED_RESOURCE_PATHS`). El `.cproject` de MRS2 2.5.0 no guarda el nombre del proyecto.
  - El archivo local `.mrs/*.mrs-workspace`, ignorado por git, se renombró y se le corrigió la ruta absoluta.
  - `make clean` borró `obj/`, que tenía rutas absolutas viejas. MRS2 lo regenera con F7.
- **Referencias en la documentación:** se reemplazaron todas (`README.md`, esta bitácora, la sesión del 2026-10-03, `linux.md` §8, `referencias.md`, la guía y el comentario de `_v1b/User/main.c`, con CRLF intacto). Las entradas anteriores de esta bitácora ya usan el nombre nuevo; en los commits anteriores a este, la carpeta se llama `CLK_CH32V203K8T6_v1`. `git grep` no encuentra el nombre viejo.
- **Verificación:** el XML de `.project` y `.launch` es válido, el nombre interno coincide con la carpeta en los cuatro archivos, y `make` compila sin advertencias. Falta que el usuario abra el proyecto en MRS2 desde la ruta nueva y pruebe F7/F8. La lista de recientes de MRS2 todavía muestra la ruta vieja.
- **Hallazgo: `make` y F7 comparten los `.o`.** Los dos sistemas de build escriben en las mismas rutas (`obj/User/main.o`, etc.), y `make` reutiliza un `.o` si es más nuevo que su fuente. Con el mismo código, el binario del 1a medía 8512 bytes antes de `make clean` y 8564 después. Lo más probable es que antes se enlazaran objetos compilados por MRS2 (`-march=rv32imacxw`). Funcionaba, pero el resultado de `make` dependía de cuál de los dos compiló al último. Hasta corregir el `Makefile`, conviene hacer `make clean` antes de `make flash` si se compiló con F7.

### Paso 1c: proyecto `CLK_CH32V203K8T_v1c` con una traza de la secuencia
El usuario creó `CLK_CH32V203K8T_v1c` con el asistente de MRS2: la plantilla [L1], con nombre interno coherente. Pidió dejarlo listo para revisar el paso 1c.
- **Base:** `main.c`, `system_ch32v20x.c` (HSI activo) y `Makefile` copiados de `_v1b`.
- **Traza agregada por Claude** (marcada `/* Paso 1c */`, sin tocar las líneas de WCH):
  - `system_ch32v20x.h`: el tipo `traza_reloj_t` y las declaraciones `extern`.
  - `system_ch32v20x.c`: las variables `traza_reloj[8]`, `traza_n`, `espera_pllrdy` y `espera_sws`, y la función `traza()` (l. 74–94). `SetSysClockTo96_HSI()` (l. 898) llama a `traza()` después de cada paso (l. 900–936), y cuenta las vueltas de los dos `while` de espera.
  - Se puede guardar en variables globales durante `SystemInit()` porque el arranque limpia `.bss` antes de llamarla (`startup_ch32v20x_D6.S`, l. 226–233 y l. 249).
  - `main.c`: `imprimir_traza_reloj()` imprime la secuencia como tabla.
- **Verificado con `make flash`:**

```
paso                              RCC_CTLR   RCC_CFGR0  HSIPRE PLLSRC PLLMUL PLLON PLLRDY SW SWS
0 inicio (despues de SystemInit)  0x00006e83 0x00000000      0      0      0     0      0  0   0
1 HSIPRE=1                        0x00006e83 0x00000000      1      0      0     0      0  0   0
2 prescalers HPRE PPRE2 PPRE1     0x00006e83 0x00000400      1      0      0     0      0  0   0
3 PLLSRC=HSI PLLMUL=x12           0x00006e83 0x00280400      1      0     10     0      0  0   0
4 PLLON=1                         0x01006e83 0x00280400      1      0     10     1      0  0   0
5 PLLRDY=1                        0x03006e83 0x00280400      1      0     10     1      1  0   0
6 SW=PLL                          0x03006e83 0x0028040a      1      0     10     1      1  2   2
7 SWS=PLL                         0x03006e83 0x0028040a      1      0     10     1      1  2   2
Vueltas esperando PLLRDY=1 : 184
Vueltas esperando SWS=PLL  : 0
```

- **Qué muestra la traza:**
  - El valor de reset que se dedujo en la sesión del 2026-10-03 (`0x00006E83`, `0x00000000`) es correcto.
  - El PLL **no** está enganchado justo después de `PLLON=1` (fila 4: `PLLRDY=0`). Tardó 184 vueltas del `while`, con la CPU todavía en el HSI a 8 MHz.
  - El cambio de `SW` a `SWS` es tan rápido que la fila 6 ya muestra `SWS=2`, y el `while` de espera dio 0 vueltas.
  - Con el depurador esto no se puede ver: mientras la CPU está detenida, el PLL se engancha igual.
- **`.cproject` sin cambios:** se quería bajar la optimización de `-Os` a `-Og` para depurar, pero no se encontró en MRS2 la lista de valores válidos de esa opción, y editarla a mano podría romper la compilación del IDE. Si se cambia, se hace desde la configuración del proyecto en MRS2.
- **`make clean` después de verificar**, para que el F7 de MRS2 compile sus propios objetos y no reutilice los de `make` (ver "`make` y F7 comparten los `.o`").

### Paso 2: el RTC como regla (`manual/CLK_projects/CLK_CH32V203K8T_v2`)
El paso 2 se detalló en la guía (`CLK_CH32V203K8T_v1a/README.md`) con datos verificados:
- en [L10]: `RTCSEL` y la división por 512 o 128 según el lote, más la nota de que la fuente no se puede cambiar hasta un reset del dominio de respaldo (pág. 56); `DBP` (pág. 27); `RSF`, `RTOFF` y `CNF` (pág. 73);
- en el SDK [L1]: `Delay_Ms` usa `p_ms = SystemCoreClock / 8000` (`debug.c`), y `RTC_BASE = 0x40002800` (`ch32v20x.h` l. 829).

El usuario creó `CLK_CH32V203K8T_v2` con el asistente dentro de una carpeta nueva, `firmware/manual/CLK_projects/`. Los `v1` quedaron donde estaban, porque MRS2 guarda rutas absolutas. Pidió que Claude escribiera el código.
- **Código:** se partió del 1b (HSI). Se agregaron:
  - `rtc_init()` en los 8 pasos de la guía, con un comentario y una cita del RM en cada uno;
  - `esperar_flag()`, con un límite de 500 ms;
  - `imprimir_bdctlr()`;
  - `hsi_hz()`, que calcula en 64 bits porque 8 000 000 × 15 625 no cabe en 32;
  - `imprimir_error()`, que muestra ppm y % solo con enteros, porque con `nano.specs` `printf` no imprime `float`;
  - un lazo de medición que lee el contador justo antes y justo después de `Delay_Ms(1000)`, para que el `printf` quede fuera del intervalo, con el promedio acumulado.
  - CRLF y ASCII. `make` compila sin avisos.
- **Resultado 2a/2b (`make flash`):** cristal listo en ~2 ms; `RCC_BDCTLR = 0x00008300` (`RTCSEL = 3`, `RTCEN = 1`); `RCC_CTLR = 0x03036e83`, con `PLLSRC = 0` y `SWS = 2`. Entre **15 698 y 15 704 tics** por "segundo", y el promedio de 16 mediciones da **f_HSI ≈ 7 961 560 Hz (−0,48 %)**.
- **Control 2c,** en una copia temporal fuera del repo, con el reloj del sistema desde el HSE: **15 625 tics exactos en las 10 mediciones**. El método está validado: el tiempo extra de las lecturas y del retardo es menor que un tic (64 µs), así que la variación de ±3 tics del 2b es del propio HSI.
  - Trampa encontrada: `RCC_HSEConfig()` apaga `HSEON` antes de encenderlo (`ch32v20x_rcc.c`), y el RM no documenta que el hardware lo proteja cuando el HSE es el reloj del sistema. En el control solo se llama si `HSERDY = 0`. Quedó anotado en la guía.
  - Después se volvió a flashear el `v2` del usuario y se hizo `make clean`.
- **Diferencia abierta:** `claude/RelojHSI` midió −0,55 % el 2026-10-02, con ventanas de TIM1 y también con el cristal encendido. Ahora da −0,48 %. Los ~700 ppm de diferencia no están explicados: puede ser deriva térmica o de alimentación entre días, o el método. Los pasos 3 y 6 sirven para averiguarlo.

### Respaldo de Claude: `firmware/claude/CLK_projects/`
A pedido del usuario, Claude copió los cuatro proyectos CLK (`v1a`, `v1b`, `v1c` y `v2`) a `firmware/claude/CLK_projects/`, con un `README.md` que los describe.
- Código, `.cproject` y `Makefile` copiados byte a byte.
- El nombre interno lleva el sufijo `_claude` en `.project`, `.template`, `.launch` y `.wvproj`, para no chocar en MRS2 con los originales, como `Blink_CH32V203K8T_manual`.
- No se copiaron `obj/`, `.mrs/` ni la guía.
- Los cuatro compilan sin avisos, con los mismos tamaños que los originales. Son una foto del 2026-10-04.

### Pendientes
- [ ] El usuario responde las preguntas del paso 1b en *Mis notas*: ¿por qué `SystemClk` sigue en 96 MHz?, ¿qué tienen que ver `HSIPRE=1` y `RCC_PLLSRC_HSI_Div2`?, ¿el cristal sigue encendido?
- [ ] Paso 1c con el depurador, en `_v1c`: breakpoint en la l. 900 de `system_ch32v20x.c`, Watch de `traza_reloj` y `traza_n`, y comparar lo que se ve al avanzar paso a paso con la traza (sobre todo la fila 4).
- [ ] El usuario revisa el `v2` en MRS2 (F7/F8 y monitor serie) y responde las preguntas del paso 2.
- [x] Paso 3: una ventana precisa con TIM1 (hecho, ver la entrada "Paso 3" más abajo). **Detallado en la guía** el 2026-10-04, con datos verificados:
  - en [L10]: PSC + 1, ATRLR y contador de repetición (pág. 214); `CEN` (pág. 223), `UIE` (pág. 228), `UIF` (pág. 230), `UG` (pág. 231), `PSC`/`ATRLR`/`RPTCR` (pág. 238–239), modo depuración (pág. 220);
  - en el SDK [L1]: `TIM_TimeBaseInit()` escribe `UG` y deja `UIF = 1`, hay que borrarlo antes de habilitar la interrupción; `RTC_GetCounter()` relee `CNTH`/`CNTL` para no fallar cuando `CNTL` da la vuelta; `TIM1_UP_IRQn` = 41.
  - Proyecto sugerido: `CLK_projects/CLK_CH32V203K8T_v3`. Usa el mismo método que `claude/RelojHSI`, así que sirve para explicar la diferencia de ~700 ppm con el paso 2.
- [x] Decidir si `CLAUDE.md` debe mencionar la carpeta de agrupación. El usuario pidió dejar escrito que **cada proyecto tiene manejo de versiones y que así se trabaja de ahora en adelante**. Se agregó a `CLAUDE.md` y al `README.md`:
  - `firmware/<autor>/<Tema>_projects/`, con un proyecto MRS2 por paso, `<Tema>_<MCU>_v<paso>[<subpaso>]`;
  - las versiones cerradas no se modifican; se avanza creando la siguiente y copiando el código;
  - un `Makefile` por versión, con `make clean` después de usarlo;
  - la guía en el `README.md` del tema;
  - el respaldo de Claude en `firmware/claude/<Tema>_projects/`, con el sufijo `_claude`;
  - la excepción de los `v1` de CLK.
- [ ] Abrir `CLK_CH32V203K8T_v1a` en MRS2 desde la ruta nueva y confirmar F7/F8.
- [ ] Evaluar que el `Makefile` compile en una carpeta propia (por ejemplo, `obj-cli/`) para no mezclar objetos con MRS2. Afecta a todos los proyectos y al `.gitignore`.

---

## 2026-10-04 — Esquema lógico del CH32V203K8T6 (`docs/esquema_logico/`)

**Objetivo:** el usuario pidió una carpeta en `docs/` con un archivo que muestre el **esquema lógico completo** que faltaba en la documentación, usando el mecanismo de **caja negra**, descargando un programa si hacía falta, con las **referencias de cada bloque y cada nombre** en el mismo PDF, y **solo para el CH32V203K8T6**. Pidió hacerlo con tiempo, para entender mejor el sistema.

### Qué se hizo
1. **Herramienta:** se eligió **schemdraw** ([R19], GitHub `cdelker/schemdraw`, MIT), que dibuja esquemas, compuertas y formas de onda en formato WaveDrom desde Python.
   - Está en el repo `extra` (`python-schemdraw` 0.19), pero `pacman` pide `sudo`, así que se instaló la 0.23 en un entorno virtual con `pip`.
   - El PDF se arma imprimiendo un HTML con Chromium sin ventana, que ya estaba instalado en el sistema.
   - Quedó documentado en `instalacion/README.md` (fila 12), en `linux.md` §9 (✅) y en `windows.md` §8 (⚠️).
2. **Datos verificados antes de dibujar,** leyendo las páginas en las copias locales y renderizando como imagen las figuras y tablas que en texto salían desordenadas:
   - **Datasheet [L11]:** tabla 2-1, columna K8 (pág. 6): USBD sí, USBHD no, 2 USART, 1 SPI, 1 I2C, sin TIM5. Fig. 2-1, diagrama de bloques (pág. 9). Fig. 2-3, árbol de relojes propio del CH32V203 (pág. 12). Pinout del K8T6 (pág. 21): sin VBAT ni PC13–PC15. Funciones de pines (pág. 23 y 25): PA8 = MCO/TIM1_CH1/USART1_CK.
   - **Manual [L10]:** tabla de `PLLMUL` del D6 (`0000` = ×2 … `1111` = ×18, pág. 44); códigos de `MCO` del D6 (pág. 43); offsets del RCC (`APB2PCENR` +0x18, `APB1PCENR` +0x1C, `BDCTLR` +0x20, `RSTSCKR` +0x24); bits de habilitación (pág. 53–54); `LSION`/`LSIRDY` (pág. 56); `HSEBYP`/`CSSON` (pág. 41–42); Fig. 2-1 de dominios de alimentación (pág. 22: **el PLL está en el dominio VDDA**); Fig. 6-1 del RTC (pág. 71); `STK_CTLR.STCLK` (pág. 124: 0 = HCLK/8).
3. **Resultado: [`docs/esquema_logico/CH32V203K8T6_esquema_logico.pdf`](esquema_logico/CH32V203K8T6_esquema_logico.pdf)**, 12 páginas en A4 horizontal:
   - portada con índice y convenciones;
   - 8 láminas: montaje, arquitectura interna, árbol de relojes en 2 partes, registros bit a bit (con 1a/1b y los bits que cambian en rojo), secuencia de arranque en formas de onda (traza del v1c), dominio de respaldo y RTC (con los 8 pasos de `rtc_init()`), y montaje de medición del paso 2;
   - 29 referencias, cada una marcada como fabricante, medida o interpretación;
   - notas con lo que no aplica al K8T6 y lo que falta confirmar.

   Las láminas también quedaron como SVG en `laminas/`, y el generador en `fuente/generar_esquema.py`.

### Problemas y cómo se resolvieron
- **Las formas de onda no se veían:** `TimingDiagram` trae un `clip-path` calculado para su posición original, y schemdraw no lo traslada con `.at()`. El script lo quita al guardar el SVG.
- **Letra con serifa en el PDF:** DejaVu Sans no está instalada, y sin una fuente de respaldo Chromium usaba Times. Se usa `Liberation Sans, Arial, Helvetica, sans-serif`.
- **Los recuadros de valor no se dibujaban:** el fondo de texto de schemdraw no aparece en el SVG. Se dibuja un rectángulo detrás.
- **Superposiciones de etiquetas y cables:** se revisó cada lámina renderizada como imagen y se reubicaron los elementos. Por ejemplo, el USB pasó a la lámina 4, la alimentación del montaje no cruza los cables de datos, y el puente PB1 ya no atraviesa los periféricos de PB2.

### Decisiones
- La base del árbol de relojes es la **Fig. 2-3 del datasheet** (CH32V203) y no la Fig. 3-3 del manual, que incluye I2S y TRNG de otros chips.
- El PDF y los SVG se versionan; el HTML intermedio y `__pycache__/` quedan en `.gitignore`.
- A pedido del usuario, el README de la carpeta, la portada del PDF y el pie de cada página indican que el esquema fue **generado con Claude** (Claude Code, modelo Claude Opus 5.5).

### Pendientes
- [ ] 🪟 Probar el generador en Windows (⚠️).
- [ ] Confirmar lo que quedó marcado en la página de notas del PDF: `RCC_CFGR0[31:28]` en el D6, que `VBAT` esté unido a VDD por dentro, y la marca del cristal Y1.

---

## 2026-10-04 — Paso 3: ventana de TIM1 (`manual/CLK_projects/CLK_CH32V203K8T_v3`)

**Objetivo:** reemplazar el `Delay_Ms` del paso 2 por ventanas de 500 ms hechas por TIM1 con interrupción, y medir el HSI contra el RTC.

### Qué se hizo
1. **Proyecto:** el usuario creó `CLK_CH32V203K8T_v3` con el asistente en `firmware/manual/CLK_projects/`. Revisión de Claude: plantilla [L1] sin cambios, nombre interno coherente, `.cproject` igual al del v2 salvo el nombre. El usuario pidió que Claude siguiera ("revisa si está bien y prosigue").
2. **Código, escrito por Claude** a partir del v2 (reloj del sistema desde el HSI y `rtc_init()`):
   - variables `volatile` compartidas con la interrupción;
   - `TIM1_UP_IRQHandler()`, que lee el RTC, guarda la diferencia, cuenta la ventana y borra `UIF`;
   - `tim1_ventana_init()`, en los 7 pasos de la guía: PSC calculado con `RCC_GetClocksFreq()`, `ARR = N − 1`, `UIF` borrado después de `TIM_TimeBaseInit()`, `TIM1_UP_IRQn` en el PFIC;
   - `esperar_ventana()`, y un lazo que descarta la primera ventana e imprime cada medición con el promedio.

   CRLF y ASCII. `make` compila sin avisos (10 664 bytes).
3. **Resultado (`make flash`):** el timer quedó con `PSC = 9599` y `ATRLR = 4999`. En 25 ventanas se contaron entre **7849 y 7853 tics** (7812,5 esperados), y el promedio de 12,5 s da **f_HSI ≈ 7 960 567 Hz (−0,49 %)** [R14 pág. 214 y 238; L1].
4. **Cierre:** `make clean` en el v3, para que F7 compile sus propios objetos. Respaldo en `firmware/claude/CLK_projects/CLK_CH32V203K8T_v3` con el nombre interno `_v3_claude`: compila sin avisos y su código es idéntico al original.

### Lo que se aprendió
- **El método no explica los ~700 ppm.** El paso 3 usa las mismas ventanas de TIM1 que `claude/RelojHSI` y da −0,49 %, igual que el paso 2 (−0,48 %), no el −0,55 % de RelojHSI. Quedan dos explicaciones: deriva entre días (temperatura o alimentación), o algo propio de RelojHSI, que tenía `MCO = HSI` activo en PA8.
- **El HSI se acelera en los primeros ~6 s después del reset** (de 7853 a ~7850 tics). El paso 2 mostró la misma tendencia (de 15 702–15 704 a 15 698). Las causas posibles son el calentamiento del chip o el efecto del cristal recién encendido; no se comprobó.
- **Los tics por ventana no alternan solo entre dos valores vecinos,** como predecía la guía. Varían ±2 por la deriva y el ruido del propio HSI.

### Pendientes
- [x] Probar si la salida `MCO = HSI` en PA8 cambia la frecuencia del HSI: no la cambia (+7 ppm, paso 6c).
- [ ] Medir unos minutos seguidos para ver cuánto dura la aceleración inicial y si se estabiliza.
- [ ] El usuario revisa el v3 en MRS2 y responde las preguntas del paso 3.
- [x] Paso 4: barrer `HSITRIM` (hecho, ver la entrada "Paso 4" más abajo). **Detallado en la guía** el 2026-10-04, con datos verificados en [L10]: calibración de fábrica y ajuste del usuario (pág. 35–36); `HSITRIM` se suma a `HSICAL`, con 16 "8 MHz ±0,25 %" y "unos 20 kHz por paso" según el manual (pág. 42). En el SDK [L1], `RCC_AdjustHSICalibrationValue()` hace lectura-modificación-escritura de `RCC_CTLR[7:3]`. Proyecto sugerido: `CLK_projects/CLK_CH32V203K8T_v4`.

---

## 2026-10-04 — Paso 4: barrido de `HSITRIM` (`manual/CLK_projects/CLK_CH32V203K8T_v4`) y archivo de preguntas

**Objetivo:** girar la perilla `HSITRIM` de 0 a 31 y medir la frecuencia del HSI en cada posición con la regla del paso 3. Además, el usuario pidió **un README donde ir dejando las preguntas**.

### Qué se hizo
1. **Proyecto:** el usuario creó `CLK_CH32V203K8T_v4` (y un `CLK_CH32V203K8T_v5` vacío, que no se tocó). Revisión de Claude: plantilla [L1], nombre interno coherente, `.cproject` igual al del v3 salvo el nombre. El usuario pidió seguir.
2. **Código, escrito por Claude** a partir del v3:
   - `trim_ir_a()` mueve el trim de a un paso con `RCC_AdjustHSICalibrationValue()` y 2 ms de pausa (precaución para el PLL; el manual no la exige);
   - `uart_vaciar()` espera la bandera `TC` antes de mover la perilla;
   - `barrido_trim()` descarta la ventana del cambio y suma 2 ventanas por trim;
   - `imprimir_tabla()` imprime la tabla al final, con el paso en Hz y el mejor trim;
   - un monitor con la perilla en el mejor trim.

   CRLF y ASCII; `make` sin avisos (11 536 bytes). Después, `make clean` y respaldo en `firmware/claude/CLK_projects/CLK_CH32V203K8T_v4` (`_v4_claude`), que compila sin avisos y tiene código idéntico.
3. **Resultado (`make flash`, `HSICAL = 110`)** [R14 pág. 35–36 y 42]:

```
trim  tics(2x)  f_HSI [Hz]  error                 paso [Hz]
  0    16277     7679548  -40056 ppm = -4.01 %       -
  1    16238     7697992  -37751 ppm = -3.78 %  +18444
  2    16198     7717002  -35374 ppm = -3.54 %  +19010
  3    16162     7734191  -33226 ppm = -3.32 %  +17189
  4    16128     7750496  -31188 ppm = -3.12 %  +16305
  5    16089     7769283  -28839 ppm = -2.88 %  +18787
  6    16047     7789618  -26297 ppm = -2.63 %  +20335
  7    16008     7808596  -23925 ppm = -2.39 %  +18978
  8    15975     7824726  -21909 ppm = -2.19 %  +16130
  9    15939     7842399  -19700 ppm = -1.97 %  +17673
 10    15918     7852745  -18406 ppm = -1.84 %  +10346
 11    15881     7871041  -16119 ppm = -1.61 %  +18296
 12    15849     7886933  -14133 ppm = -1.41 %  +15892
 13    15811     7905888  -11764 ppm = -1.18 %  +18955
 14    15767     7927951   -9006 ppm = -0.90 %  +22063
 15    15732     7945589   -6801 ppm = -0.68 %  +17638
 16    15701     7961276   -4840 ppm = -0.48 %  +15687  <- fabrica
 17    15664     7980082   -2489 ppm = -0.25 %  +18806
 18    15625     8000000      +0 ppm = +0.00 %  +19918  <- mas cerca de 8 MHz
 19    15587     8019503   +2437 ppm = +0.24 %  +19503
 20    15552     8037551   +4693 ppm = +0.47 %  +18048
 21    15515     8056719   +7089 ppm = +0.71 %  +19168
 22    15474     8078066   +9758 ppm = +0.98 %  +21347
 23    15440     8095855  +11981 ppm = +1.20 %  +17789
 24    15410     8111616  +13952 ppm = +1.40 %  +15761
 25    15375     8130081  +16260 ppm = +1.63 %  +18465
 26    15357     8139611  +17451 ppm = +1.75 %   +9530
 27    15323     8157671  +19708 ppm = +1.97 %  +18060
 28    15295     8172605  +21575 ppm = +2.16 %  +14934
 29    15262     8190277  +23784 ppm = +2.38 %  +17672
 30    15222     8211799  +26474 ppm = +2.65 %  +21522
 31    15187     8230724  +28840 ppm = +2.88 %  +18925
Paso promedio: 17779 Hz
```

4. **Archivo de preguntas:** se creó [`firmware/manual/CLK_projects/README.md`](../firmware/manual/CLK_projects/README.md).
   - Junta las 23 preguntas para pensar de los pasos 1 a 4, incluidas las del 1b y del 1c, que antes solo estaban en el chat.
   - Cada una tiene un espacio `> Tu respuesta:` y un indicador ⬜/✅, más una tabla con el conteo por paso.
   - La sección *Mis notas* de la guía ahora apunta a ese archivo.
   - Se agregó a `CLAUDE.md` como regla de los proyectos versionados: las preguntas van en `<Tema>_projects/README.md`. Para no chocar con eso, la guía de los temas nuevos pasa a `<Tema>_projects/GUIA.md`.

### Lo que se aprendió
- **El paso no es de "unos 20 kHz":** el promedio es de **17 779 Hz** y va de 9 530 Hz (25→26) a 22 063 Hz (13→14). Los pasos chicos caen en los mismos lugares que en la tabla E2 de RelojHSI (9→10 y 25→26), así que es una propiedad del chip.
- **El trim 16 no cumple el "8 MHz ±0,25 %" del manual:** da −0,48 % a temperatura ambiente.
- **Los ~700 ppm de diferencia con RelojHSI son un corrimiento global:** toda la curva se movió lo mismo (−4,08 → −4,01 %, −0,55 → −0,48 %, +2,80 → +2,88 %). Esto descarta el método; quedan la deriva entre días o la salida MCO de RelojHSI.
- **El trim 18 se engancha al cristal otra vez:** el barrido da 15 625 tics exactos, y el monitor muestra 46 ventanas seguidas que alternan 7813/7812 sin repetirse (23 s, deriva 0). Los trims vecinos quedan simétricos (17: −0,25 %, 19: +0,24 %).

### Pendientes
- [ ] El usuario responde las preguntas en `firmware/manual/CLK_projects/README.md`.
- [x] Paso 5: el `BRR` de la UART (ver la entrada "Paso 5" más abajo).
- [ ] Siguen abiertos: la prueba de MCO = HSI en PA8 y la aceleración del HSI en los primeros segundos.

---

## 2026-10-04 — Paso 5: el `BRR` de la UART (`manual/CLK_projects/CLK_CH32V203K8T_v5`)

**Objetivo:** encontrar cuánto error de velocidad aguanta la UART antes de romperse, desajustando el `BRR` con el HSI enganchado al cristal como referencia.

### Qué se hizo
1. **Guía:** se detalló el paso 5 con datos verificados en [L10]: baudios = PCLK / (16 × USARTDIV), con USARTDIV = DIV_M + DIV_F/16, y USART1 en PCLK2 (pág. 294–295); tolerancia del receptor ~3 % (pág. 295); `USARTx_BRR`: DIV_Mantissa [15:4] y DIV_Fraction [3:0] (pág. 303). Como BRR = 16 × USARTDIV, baudios = PCLK2 / BRR. Las 6 preguntas se agregaron a `firmware/manual/CLK_projects/README.md`.
2. **Proyecto:** el usuario creó `CLK_CH32V203K8T_v5` (plantilla [L1], nombre coherente, `.cproject` igual al del v4) y pidió seguir.
3. **Código, escrito por Claude** a partir del v4:
   - 5a: trim 18 como referencia, midiendo f_HSI con 4 ventanas;
   - 5b: `probar_brr()` anuncia la prueba con el `BRR` normal, manda el patrón `ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789` con el `BRR` desajustado y deja la línea en reposo 3 ms; antes de cada cambio de `BRR` espera la bandera `TC`;
   - el desajuste va de a 1 unidad hacia los dos lados, hasta ±9 %;
   - se quitaron el barrido de trim y su tabla; se agregaron `ppm_de()` e `imprimir_ppm()`.

   CRLF y ASCII; `make` sin avisos (12 452 bytes). Después, `make clean` y respaldo en `firmware/claude/CLK_projects/CLK_CH32V203K8T_v5` (`_v5_claude`), que compila sin avisos y tiene código idéntico.
4. **Resultado (`make flash`; captura binaria analizada en el PC con un script):**
   - **Referencia:** f_HSI = 8 000 000 Hz en el trim 18, PCLK2 = 96 000 000 Hz. `BRR` = 833 (DIV_M = 52, DIV_F = 1) da 115 246 bps (+0,04 %).
   - **150 pruebas** (`BRR` de 764 a 915). Transmisor más rápido: última intacta en `BRR` = 785 (**+6,16 %**), primera rota en 784 (+6,29 %). Transmisor más lento: última intacta en `BRR` = 876 (**−4,87 %**), primera rota en 877 (−4,98 %). En los dos sentidos el corte es limpio.

### Lo que se aprendió
- **El receptor del WCH-LinkE aguanta de −4,87 % a +6,16 %.** Coincide con la E3b de `claude/RelojHSI` (−4,77 a +6,15 %, con pasos de 2), ahora con resolución de ~0,12 %.
- **Lo primero que se rompe es el bit 7,** el último de datos: `D` (0x44) llega como `Ä` (0xC4). Con el transmisor más rápido se rompen letras y dígitos. Con el transmisor más lento, solo las letras: los dígitos (bit 6 = 0) llegan bien. Es lo que se espera si la muestra del bit 7 cae en el bit vecino: el de parada (1) o el bit 6.
- 💡 **Interpretación:** el centro de la ventana está en +0,65 %. Puede ser que el Link muestree después del centro de cada bit, o que su reloj esté corrido. No está comprobado.
- **Para el proyecto:** dos nodos con HSI de 0 a 70 °C pueden diferir hasta ~2,6 %. Eso está dentro de lo que aguanta el Link, pero muy cerca del ~3 % que pide el manual para la suma de errores. Medir el receptor de un CH32 sigue pendiente.

### Pendientes
- [ ] Medir la tolerancia del receptor de un **CH32**: lazo USART1 TX (PA9) → USART2 RX (PA3) con un jumper.
- [x] Paso 6: HSE encendido y apagado, con el LSI como regla (ver la entrada "Paso 6" más abajo).
- [ ] El usuario responde las preguntas del paso 5.

---

## 2026-10-04 — Paso 6: el enganche HSI↔HSE (`manual/CLK_projects/CLK_CH32V203K8T_v6`)

**Objetivo:** el último paso del plan. Medir si el cristal, cuando oscila, cambia al HSI (con el LSI como regla), repetir la prueba de fase del trim 18 y, como extra, comprobar si la salida MCO influye en el HSI.

### Qué se hizo
1. **Guía:** se detalló el paso 6 con datos verificados en [L10]: `RCC_RSTSCKR` (`LSION`/`LSIRDY`) y `RTCSEL` = 10 para el LSI, con la fuente fija hasta un `BDRST` (pág. 56); MCO por PA8 (pág. 39 y 43). El LSI va de 25 a 60 kHz según [L11, pág. 47]. Las 7 preguntas se agregaron a `firmware/manual/CLK_projects/README.md`.
2. **Proyecto:** el usuario creó `CLK_CH32V203K8T_v6` (plantilla [L1], nombre coherente, `.cproject` igual al del v5) y pidió "haz lo tuyo".
3. **Código, escrito por Claude** a partir del v5:
   - `rtc_init(fuente)` acepta el LSI o el HSE y hace un `BDRST` en cada cambio;
   - `medir_n()`, `hse_encender()` y `corrimiento_ppm()`, que calcula (a + c − 2b) / 2b para cancelar la deriva de la regla;
   - `e6a_lsi()`: trims 15 a 21, con el cristal apagado, encendido y apagado, 8 ventanas cada uno;
   - `e6b_fase()`: trims 17 a 19, 64 ventanas, contando las ventanas repetidas;
   - `mco_hsi()` y `e6c_mco()`: trim 16 con MCO apagado, encendido y apagado.

   CRLF y ASCII; `make` sin avisos (12 428 bytes). Después, `make clean` y respaldo en `firmware/claude/CLK_projects/CLK_CH32V203K8T_v6` (`_v6_claude`), que compila sin avisos y tiene código idéntico.
4. **Resultado (`make flash`, ~3,5 min):**
   - **6a** (regla LSI, `RCC_BDCTLR = 0x00008200`, ~150 000 tics en 4 s, o sea un LSI de ~37 kHz): con el HSE encendido, el HSI se acelera **+651, +889, +841, +234, +194, +500 y +451 ppm** en los trims 15 a 21.
   - **6b** (regla HSE, 64 ventanas, 500 000 tics esperados):
     - trim 17: 501 146 tics (+1146, −0,23 %), 23 ventanas repetidas;
     - **trim 18: 499 993 tics (−7, +14 ppm), 9 repetidas**;
     - trim 19: 498 786 tics (−1214, +0,24 %), 26 repetidas.
   - **6c** (trim 16, regla HSE): tics con MCO apagado, encendido y apagado: 62 806, 62 805 y 62 805, o sea **+7 ppm**. El f_HSI con MCO apagado es 7 961 150 Hz (−0,49 %).

### Lo que se aprendió
- **El HSE acelera al HSI** de +194 a +889 ppm. Se confirma la E2b de `claude/RelojHSI` (+300 a +950); los trims 18 y 19 se aceleran menos.
- **El trim 18 está en el borde del enganche.** En el paso 4 estuvo enganchado durante 23 s sin desvío. En el 6b quedó a +14 ppm, ~150 veces más cerca de 8 MHz que sus vecinos, pero con 7 tics de deslizamiento en 32 s. 💡 Interpolando entre los trims 17 y 19, el trim 18 libre estaría cerca de +74 ppm, en el límite del rango de enganche: a veces se engancha y a veces solo queda "tironeado" (*pulling*).
- **La salida MCO no influye** (+7 ppm, menos que la resolución de ~16 ppm). Los ~700 ppm de diferencia con RelojHSI no vienen ni del método (paso 3) ni del MCO: son un corrimiento global del HSI entre días (paso 4), quizás por temperatura o alimentación, sin comprobar. Se actualizó la nota del esquema lógico y se regeneró el PDF.
- La guía de conceptos (paso 11) quedó con estos datos, y la pregunta 6.4 se reescribió para distinguir el enganche del *pulling*.

### Estado del plan
**Los 6 pasos del estudio del reloj quedaron hechos y verificados en la placa** (v1a a v6, cada uno con su respaldo en `claude/`). Solo falta el 1c con el depurador, que es del usuario.

### Pendientes
- [ ] El usuario responde las 36 preguntas de `firmware/manual/CLK_projects/README.md`.
- [ ] Medir el HSI a distintas temperaturas (en caliente y en frío) para explicar los ~700 ppm entre días, y para ver cómo cambia el rango de enganche del trim 18.
- [ ] Tolerancia del receptor de un CH32 (lazo PA9 → PA3).
- [ ] E4: dos placas. ¿Dos CH32V203 conectados se enganchan entre sí?

## 2026-10-04 — Paso 1c con el depurador (`manual/CLK_CH32V203K8T_v1c`)

**Objetivo:** recorrer `SetSysClockTo96_HSI()` línea por línea con el depurador y comparar lo que se ve con la traza que guarda el propio programa. El usuario preguntó si hacía falta otro proyecto: no, se usó el v1c tal como estaba.

### Qué se hizo
1. **Depuración desde la terminal:** `make` y `make flash` del v1c, `openocd-mrs2-riscv` como servidor (puerto 3333) y el GDB 8.3 del toolchain como cliente, con un guion (`depurar_1c.gdb`). El guion:
   - para con `hbreak` en la l. 900 de `system_ch32v20x.c`, la primera instrucción;
   - avanza con `next` hasta la dirección de la l. 936, sin contar pasos, porque un `next` de más sale de la función;
   - imprime `RCC_CTLR`, `RCC_CFGR0` y `EXTEN_CTR` después de cada línea;
   - deja correr hasta `main()` y muestra `traza_reloj`, `traza_n` y las vueltas de espera;
   - al final compara la flash con el `.elf` (`compare-sections .text`).
2. **Resultado del recorrido:**

   | Después de ejecutar | `RCC_CTLR` | `RCC_CFGR0` | Qué cambió |
   |---|---|---|---|
   | l. 901 (`HSIPRE`) | `0x00006e83` | `0x00000000` | `EXTEN_CTR` `0x...a40` → `0x...a50`: `HSIPRE` = 1 |
   | l. 905–909 (prescalers) | `0x00006e83` | `0x00000400` | `PPRE1` = ÷2 |
   | l. 913–915 (PLL) | `0x00006e83` | `0x00280400` | `PLLMUL` = `1010` (×12), `PLLSRC` = 0 |
   | l. 919 (`PLLON`) | `0x03006e83` | `0x00280400` | `PLLON` = 1 **y ya `PLLRDY` = 1** |
   | l. 928–929 (`SW`) | `0x03006e83` | `0x0028040a` | `SW` = 2 **y ya `SWS` = 2** |

   La traza del programa en la corrida depurada tuvo 8 filas (0 a 7), con **0 vueltas** esperando `PLLRDY` y 0 esperando `SWS`. Corriendo libre (traza por la serie, después de volver a flashear), la fila 4 vale `0x01006e83` (`PLLRDY` = 0), con **184 vueltas** esperando `PLLRDY` y 0 esperando `SWS`. Flash `matched` al terminar.
3. **Guion guardado** en `firmware/claude/CLK_projects/CLK_CH32V203K8T_v1c/depurar_1c.gdb`, en el respaldo de Claude, porque el original de `manual/` es del usuario. Sirve para los dos proyectos, porque el código es idéntico. Se documentó en la guía (paso 1, *Opcional: con el depurador*) y en el README del respaldo. Para la instalación, fila 13 de `docs/instalacion/README.md`, `linux.md` §10 (✅) y `windows.md` §9 (⚠️). Las referencias son R20 y R21 (🔎, usadas de memoria).
4. Se agregó la pregunta **1.7** (el breakpoint pegado en la flash) a `firmware/manual/CLK_projects/README.md`. Al final, `make clean` en el v1c.

### Problemas y cómo se resolvieron
- **Faltaba la fila 0 de la traza** en las primeras corridas con el depurador (filas 1 a 7, `traza_n` = 7), y el `continue` hacia `main()` paraba con un `SIGTRAP` en 0x52c en vez de en el breakpoint. Después, al conectarse, el chip aparecía detenido en lugares raros (0x4c8, 0x52e, 0x450, `WWDG_IRQHandler`), y corriendo solo no imprimía nada.
  - Pistas:
    - `stepi` en 0x450 no avanzaba (41 veces seguidas);
    - corriendo solo, el chip caía en el manejador por defecto con `mcause` = 3 (*Breakpoint*) y `mepc` = 0x450 [R20];
    - `compare-sections .text` dio `MIS-MATCHED`.
  - **Causa:** se comparó un volcado de la flash con el `.elf`. Solo diferían dos lugares, ambos con `0x9002` (`c.ebreak`):
    - **0x450**: debía tener `0x3741`, el `jal traza` de la fila 0;
    - **0x52c**: debía tener `0xb125`, el salto de vuelta al final de `SystemInit()`.

    Las dos direcciones coinciden con breakpoints de la primera corrida, que se abortó con el programa corriendo: el `hbreak` de la l. 900 y el temporal que pone `next` al volver de la llamada de la l. 936. GDB los pidió como breakpoints de hardware, pero quedaron escritos en la flash como `c.ebreak`, y nadie restauró la instrucción original. No se averiguó en qué momento exacto se escribieron. Desde ahí, la llamada de la fila 0 ya no existía en la flash.
  - **Solución:** `make flash` (con `Verified OK`). La corrida libre volvió a dar las 8 filas y 184 vueltas, y la corrida limpia con el depurador terminó con la flash `matched`.
- **GDB no veía el reset:** después de `monitor reset halt`, `$pc` seguía mostrando el valor viejo. Se resuelve con `flushregs`.
- **GDB 8.3 se cae al hacer `detach`** (`internal-error: inferior_thread(): Assertion 'tp' failed`). Es inofensivo; con `disconnect` sale limpio.
- **El chip no siempre queda corriendo** al soltarlo desde GDB (con `monitor reset run` o `monitor wlink_reset_resume` dentro de la sesión, a veces apareció detenido en 0x0). Lo que sí funcionó fue cerrar el servidor y ejecutar `openocd-mrs2-riscv -c init -c wlink_reset_resume -c exit`, que es el final de `make flash`.
- **`pkill -f`/`pgrep -f` mataron a la propia shell de Claude** (el patrón aparecía en su línea de comandos). Ahora OpenOCD se cierra con `kill <PID>`, buscando el PID con `ps -eo pid,comm`.

### Lo que se aprendió
- **El depurador detiene la CPU, no los relojes.** Mientras GDB espera entre un `next` y el siguiente, el PLL sigue andando y se engancha. Por eso, con el depurador, `PLLRDY` ya vale 1 justo después de `PLLON = 1`, y el programa cuenta 0 vueltas de espera en vez de 184. Es el efecto del observador: en una simulación de Vivado el tiempo se detiene para todo el circuito; en el chip, solo para la CPU (lo mismo que pasa con los timers si no se activa `DBGMCU_TIM1_STOP`, ver [L1]). La traza del 1c (corriendo libre) y el depurador se complementan: el depurador muestra el orden y el valor de cada bit, y la traza muestra los tiempos reales.
- **`SW` y `SWS` aparecen juntos** en los dos casos: el cambio de fuente al PLL fue inmediato (0 vueltas, también corriendo libre).
- **Un breakpoint puede quedar pegado en la flash** si la sesión se corta con el programa corriendo. El síntoma engaña: el programa parece fallar donde no hay ningún error en el código. Por eso el guion termina con `compare-sections`.

### Estado del plan
El paso 1 queda completo: 1a, 1b, 1c con traza y 1c con depurador. Con esto, **los 6 pasos del estudio del reloj están hechos y verificados en la placa**.

### Pendientes
- [ ] El usuario responde las 37 preguntas de `firmware/manual/CLK_projects/README.md` (se agregó la 1.7).
- [ ] Probar la depuración desde la GUI de MRS2 (breakpoint en la l. 900, *Step Over*, panel Watch) y confirmar si al terminar deja la flash intacta.
- [ ] Confirmar en R20 y R21 los datos que se usaron de memoria.
- [ ] Siguen los pendientes del paso 6: medir en caliente y en frío, la tolerancia del receptor de un CH32 (PA9 → PA3) y E4 con dos placas.

## 2026-10-04 — Guía del tema NEU: neuronas y *spikes* con dos placas (`manual/NEU_projects/GUIA.md`)

**Objetivo:** el usuario preguntó con qué seguir después del estudio del reloj. La idea con el profesor es conectar otro CH32V203K8T6 y comunicarlos simulando dos neuronas. Se confirmó que es el paso correcto (es el E4 pendiente), y el usuario pidió la guía para llegar ahí por etapas.

### Qué se hizo
1. **Tema nuevo, `NEU`**, con la convención de versiones: `firmware/manual/NEU_projects/` con `GUIA.md` (guía de estudio) y `README.md` (35 preguntas con `> Tu respuesta:`). Las versiones `NEU_CH32V203K8T_v1…v6` las crea el usuario al avanzar.
2. **Seis etapas**, con el formato de la guía del CLK (lectura previa con páginas del visor, partes a/b/c, predicción, *Qué deberías ver*, depurador opcional, preguntas y ejemplo para comparar):
   1. el *spike*: salida por PA5 y entrada por PA6 con EXTI6 (`EXTI9_5`, n.º 39) [L10, págs. 88–89, 99–103, 130, 145–147 y 156];
   2. medir el ISI con la captura de entrada de TIM3_CH1 en PA6, en modo PWM input con reset [L10, págs. 33, 136 y 249–270];
   3. una neurona LIF entera, con un tic de 1 ms [R22, §1.3];
   4. E4a: la placa B mide los *spikes* de A con su propio reloj;
   5. E4b: sinapsis A → B;
   6. E4c: acoplamiento mutuo y sincronización [R18, por revisar].
3. **Pines** elegidos en [L11, pág. 24] y `docs/hardware.md`:
   - PA5 (salida) y PA6 (entrada, `TIM3_CH1` por defecto [L10, pág. 136]) están lado a lado en el header P1, así que un jumper hace el lazo;
   - PA4 sirve de generador de prueba;
   - quedan libres PA9/PA10 (`printf`) y PA13/PA14 (SWD).
4. **Simulación** `firmware/claude/NEU_projects/sim_lif.py`, con la misma aritmética entera propuesta para el chip (fuga `u -= u >> k`, entradas y disparo). De ahí salen los valores esperados:
   - **3a** (k = 4, θ = 1000): reobase entre `I` = 62 y 63; ISI de 66, 16 y 3 tics con `I` = 63, 100 y 400;
   - **3b** (`w` = 300): dispara con una entrada cada 5 tics, pero nunca con una cada 6;
   - **5**: escalera n : 1 entre `w` = 640 (6 : 1) y `w` = 1000 (1 : 1);
   - **6** (k = 6, θ = 10 000, ISI de 96 tics, relojes 0,5 % distintos): sin acoplamiento la fase recorre todo el ciclo, y con `w` ≥ 100 se engancha entre 0 y 0,011.
5. Se actualizaron el README general (fila NEU y árbol), `docs/instalacion/` (fila 14, Linux §11 ✅ y Windows §10 ⚠️) y `docs/referencias.md`: R22 nueva; L10, L11 y L13 con las páginas y archivos usados; y R18 con una nota.

### Problemas y decisiones
- **Contradicción en el RM sobre `CC1S`:** la pág. 249 dice que TI1 como entrada de IC1 es `10b`, pero la pág. 250 (modo PWM input) y la descripción del registro (pág. 266) dicen `01b` [L10]. La biblioteca usa `TIM_ICSelection_DirectTI = 0x0001` (`ch32v20x_tim.h`, l. 281), así que vale `01b`. Quedó como "trampa" en la etapa 2 y como pregunta 2.4.
- **Reloj de TIM2 y TIM3:** con `PPRE1` = ÷2, PCLK1 = 48 MHz, y la Fig. 3-3 dice que el timer recibe ×2 cuando el prescaler de PB1 no es 1: 96 MHz [L10, pág. 33].
- **Sin punto flotante:** OpenOCD lee `misa = 0x40901105` (RV32IMAC, sin F ni D), así que la neurona usa enteros.
- **HSI desde la etapa 1:** con el cristal oscilando el HSI se acelera (CLK, paso 6), y la red tiene que funcionar sin cristal.
- **R18 sigue 🔎:** el PDF de Mirollo y Strogatz es un escaneo sin texto. La etapa 6 lo cita como "por revisar" y se apoya en la simulación propia.
- Los valores de la placa que no se pueden calcular (el pulso más corto que detecta EXTI, la latencia de la interrupción y la fase real en la etapa 6) quedaron como ‹por medir›.

### Pendientes
- [ ] El usuario empieza la etapa 1 (`NEU_CH32V203K8T_v1`). Puede calentar antes con el ejemplo EXTI0 en `manual/EXTI_CH32V203K8T`.
- [ ] Conseguir la segunda placa y, si se puede, un segundo WCH-LinkE o un adaptador USB-serie (etapas 4 a 6).
- [ ] Al cablear, actualizar `docs/hardware.md` con el jumper PA5 → PA6 y, después, el cableado entre placas.
- [ ] Siguen los del CLK: las 37 preguntas, medir en caliente y en frío, y la tolerancia del receptor de un CH32.

## 2026-10-05 — Recopilatorio de relojes para imprimir (`manual/NEU_projects/Recopilatorio_relojes_CH32V203K8T6.pdf`)

**Objetivo:** el usuario quiere imprimir solo las páginas útiles de los PDF, no los documentos completos, para dibujar a mano el circuito lógico de la placa, con foco en los relojes HSE, HSI, LSE y LSI ("creo que hay uno que no va"). Pidió un PDF de 30 páginas como máximo, hecho sobre todo con páginas copiadas de las fuentes, en `NEU_projects`.

### Qué se hizo
1. **Fuentes revisadas y elegidas:**
   - **Encontrado:** el paquete EVT trae los esquemáticos oficiales de las placas (`CH32V20xSCH.pdf`). La pág. 14 es la de la CH32x203K (la 15 es idéntica) [L17].
   - **Datasheet** [L11]: diagrama de bloques (9), pinout (21), tabla de pines (23), HSE con cristal (46), HSI y LSI (47).
   - **Manual** [L10]: árbol de relojes (33), §3.3.2–3.3.6 (36–39), `RCC_CTLR` (41–42), `RCC_CFGR0` (43–46), `RCC_BDCTLR`/`RCC_RSTSCKR` (55–57) y `EXTEN_CTR` (618–619).
   - **Placa** [L6, pág. 6].
   - **Esquema lógico del proyecto:** láminas 3, 4, 5, 6 y 7.
2. **El PDF** (30 páginas, 3,9 MB), en cuatro partes: la placa (3–4), el chip por fuera (5–7), los relojes por dentro (8–18) y los registros (19–30). Las págs. 1 y 2 son propias:
   - **pág. 1:** portada, índice y fuentes;
   - **pág. 2:** tabla de los cuatro osciladores más el PLL (qué es, frecuencia, pines, ON/RDY, uso, si existe en el K8T6, páginas), un orden sugerido para dibujar, tu configuración HSI (`RCC_CTLR = 0x03006E83`, `RCC_CFGR0 = 0x0028040A`, `EXTEN_CTR = 0x00000A50`) y la leyenda de las láminas.
3. **Cada página copiada** se achica un poco y lleva arriba una franja con su número, el título, qué mirar y la fuente exacta. Los resaltados van en amarillo (lo que usa el chip) y en rojo (lo que no existe en el K8T6: el LSE, sus pines y VBAT). Se ubican buscando el texto con `pdftotext -bbox` al generar, salvo algunos rectángulos fijos.
4. **Generador** en `firmware/claude/NEU_projects/recopilatorio/` (`generar_recopilatorio.py` y `paginas_propias.html`). Se revisaron las 30 páginas renderizadas.
5. **Documentación:** `docs/hardware.md` (HSE de 8 MHz con C7/C8 de 22 pF según el esquemático, y sin cristal de 32,768 kHz), `docs/referencias.md` (L17 nueva; L6, L10 y L11 con las páginas), `docs/instalacion/` (fila 15, Linux §12 ✅ y Windows §11 ⚠️), la guía NEU y los README.

### Problemas y cómo se resolvieron
- **`~/.venvs/esquema` no existía**, aunque la instalación §9 lo daba como verificado. Se creó de nuevo con schemdraw, pypdf, reportlab y cryptography.
- **Los PDF de WCH vienen cifrados** (AES, contraseña de usuario vacía). pypdf necesita `cryptography` para abrirlos.
- **Permisos de los PDF de WCH** (`qpdf --show-encryption`): imprimir y "extraer texto y gráficos para cualquier fin" están permitidos, pero "armar el documento" (insertar, rotar o borrar páginas del original) no. El recopilatorio no modifica los originales: copia contenido a un documento nuevo, con la fuente en cada página, para estudio personal.
- **Repo privado** (`gh repo view`): por eso el PDF (3,9 MB) se sube al repo, aunque los PDF oficiales completos sigan fuera de git por tamaño. Si el repo se hiciera público, habría que sacarlo.
- **`RCC_CFGR0` ocupa 4 páginas, no 3:** `HPRE`, `SWS` y `SW` están en la pág. 46. Para no pasar de 30, se dejó fuera la portada del esquema lógico, y su leyenda se resumió en la pág. 2.
- **La pág. 35 del manual** (el comienzo del §3.3.2) no se incluyó, porque casi toda es la figura del V208. Su primera frase está citada en la franja de la pág. 9.
- **El índice de la pág. 1 desbordaba** sobre la pág. 2. Se usaron títulos cortos en el índice, y las páginas propias ahora recortan lo que desborda.

### Pendientes
- [ ] El usuario imprime el recopilatorio. Las págs. 3 y 15 a 19 son apaisadas: conviene dejar que la impresora las rote sola.
- [ ] Siguen los de la guía NEU y del CLK.

## 2026-10-05 — Glosario de siglas (`manual/NEU_projects/Glosario_siglas_CH32V203K8T6.pdf`)

**Objetivo:** el usuario pidió un PDF aparte con el significado de todas las siglas (SWS, SW, PLL, PLLMUL, HSIPRE, HSICAL…).

### Qué se hizo
1. **La lista de siglas** salió de la documentación del proyecto: se buscaron las palabras en mayúsculas de la guía del CLK, la guía NEU, las preguntas, la guía de conceptos, la sesión del 2026-10-03, `hardware.md` y el recopilatorio.
2. **Las descripciones de los campos de registro** se sacaron del texto del RM, campo por campo [L10]:
   - **Reloj y RCC:** `RCC_CTLR`, `RCC_CFGR0`, `RCC_BDCTLR`, `RCC_RSTSCKR`, `RCC_APBxPCENR` y `EXTEN_CTR`.
   - **Respaldo y energía:** RTC y `PWR_CTLR.DBP`.
   - **Interrupciones:** PFIC/NVIC/VTF, EXTI y DBGMCU.
   - **Periféricos:** GPIO/AFIO, TIM2–TIM4 y USART.

   Se verificaron los números de bit de los campos de los timers y del RTC. En la columna *Viene de*, lo que va entre comillas es literal del RM, y lo demás es la lectura del nombre.
3. **El PDF (9 páginas, 187 entradas):**
   - **pág. 1:** "Cómo se arma un nombre de WCH", con piezas como ON/RDY/EN/PRE/MUL/SRC/SEL/S/BYP/CAL/TRIM/IE/IF/OF, `[m:n]`, `R32_` y RW/RO/RW0; y "Cómo se lee CH32V203K8T6", según la regla de nombres del datasheet [L11, pág. 64];
   - **págs. 2–9:** el glosario de la A a la Z, con columnas sigla (color por tema), viene de, qué significa, dónde (registro y bits, dirección o pin) y fuente (página del RM o del DS, o página del recopilatorio).
4. **Generador** en `firmware/claude/NEU_projects/glosario/` (`generar_glosario.py` con los datos y `plantilla.html`), con el mismo venv. Se revisaron las 9 páginas renderizadas.
5. Se actualizaron la guía NEU, los README, `docs/instalacion/` (fila 15, Linux §12 y Windows §11) y `docs/referencias.md` (L10 y L11).

### Lo que se aprendió (y se verificó)
- **El nombre del chip se decodifica con la regla del DS, pág. 64:** CH32 + V (QingKe RISC-V) + 2 (QingKe V4 **sin punto flotante**) + 03 (uso general) + K (32 pines) + 8 (64 KB de flash) + T (LQFP) + 6 (−40 a 85 °C).
- **`PLLMUL` en el V20x_D6** va de ×2 a ×16, y el código 1111 da ×18: no hay ×17 [L10, pág. 44].
- **PFIC = Programmable Fast Interrupt Controller** [L11, pág. 16]. El SDK conserva el nombre NVIC de los ARM (`NVIC_Init`), aunque configura el PFIC.
- **`HB` y `PB1`/`PB2` son los nombres de WCH para el AHB y el APB1/APB2 de ARM:** el RM llama "HB Peripheral Clock Enable Register" a `RCC_AHBPCENR` [L10, pág. 40].
- **`RCC_RSTSCKR`:** el RM lo llama solo "Control/Status Register", y ahí están `LSION`/`LSIRDY`.

### Pendientes
- [ ] Si en las etapas NEU aparecen siglas nuevas, se agrega una fila a `SIGLAS` y se regenera el glosario.

## 2026-10-05/06 — Repaso guiado del CLK (v1a a v3) y versión de referencia de la etapa 1 de NEU

**Objetivo:** antes de empezar con las dos placas, el usuario pidió entender para qué sirvió cada versión del CLK y la matemática del *spike*, y repasar el código versión por versión "como alguien que no entiende nada", avanzando solo cuando dijera "siguiente código". Al terminar el v3 pidió pasar a NEU, y que Claude escribiera primero su propia versión.

### Qué se hizo
1. **Para qué sirvió el CLK** (en el chat): el puente entre cada versión y las etapas de NEU. v1 = elegir el reloj, v2–v3 = medirlo, v4 = moverlo, v5 = qué se rompe, v6 = qué lo perturba.
2. **La matemática del *spike*** (en el chat): el LIF como un RC con comparador [R22, §1.3]; la solución con corriente constante y la reobase; la versión entera del chip (`u -= u >> 4`, τ ≈ 15,5 tics, u∞ = 16·I, u[n] = 16·I·(1 − (15/16)ⁿ), ISI = 16 con I = 100); la detección de coincidencias (con w = 300, la entrada cada 5 tics llega a 1088 y dispara, y cada 6 tics se queda en 934 y no); los códigos por frecuencia y temporal; el error entre relojes, ISI·(1 + ε_B − ε_A); y la sincronización por la subida cóncava. Los números se comprobaron con `sim_lif.py`.
3. **Recorrido del código, del v1a al v3**, con archivo y línea en cada fragmento, y preguntas cortas para la hoja del usuario. Dudas que aparecieron y cómo se aclararon:
   - **"¿96 MHz a partir del cristal?":** en el v1a sí, porque la plantilla viene con el HSE (`system_ch32v20x.c`, l. 25). El cambio al HSI es el v1b.
   - **`HSICAL` y `HSITRIM`:** la calibración de fábrica (solo lectura, 110 en este chip) y la perilla del usuario, que se suman [L10, pág. 36 y 42]. Se usó la tabla del v4.
   - **`>>` corre bits, no bytes;** la máscara y el corrimiento son dos cosas separadas (`0xF8` = unos en los bits 7..3).
   - **`while ((CFGR0 & RCC_SWS) != 0x08)`:** como no se corre, `SWS = 2` en los bits 3..2 vale 8. Las dos formas de comparar un campo: bajar el campo o subir el valor.
   - **El usuario se perdió** cuando se mezcló código de `startup_ch32v20x_D6.S`, `system_ch32v20x.c` y `main.c` sin decir de qué archivo era cada parte. Se rehízo con el recorrido del arranque archivo por archivo. Desde entonces, cada fragmento lleva su archivo y su línea.
   - **Qué son TIM1…TIM4 y por qué hay varios:** contadores de hardware alimentados por el SYSCLK (por eso miden "según el HSI"), con 4 canales cada uno (captura, comparación, PWM, un pulso, enlace entre timers). Hay varios para hacer cosas en paralelo, porque cada uno va a pines fijos y tienen capacidades distintas. Tabla de todos los timers del K8T6 [L11, pág. 6 y 18].
   - El usuario respondió las preguntas del v1a y del v1b. El v1c le quedó a medias y decidió seguir. Del v1c, para NEU, alcanza con la traza (grabar e imprimir después) y con que el depurador detiene la CPU y no los relojes. Los v4 a v6 no se repasaron.
4. **Versión de referencia de Claude de la etapa 1:** `firmware/claude/NEU_projects/NEU_CH32V203K8T_v1/` (nombre interno `NEU_CH32V203K8T_v1_claude`).
   - **Base:** `claude/CLK_projects/CLK_CH32V203K8T_v3`, un proyecto creado con el asistente de MRS2. Se comprobó que `Core/`, `Debug/`, `Ld/`, `Peripheral/` y `Startup/` son idénticos a la plantilla del SDK; el `.cproject` y el `.launch` son los que genera el asistente. Se copió con `cp` (CRLF intacto), se corrigió el nombre interno en `.project`, `.template` y `.launch`, se renombró el `.wvproj`, y quedó el reloj desde el HSI (l. 25 y 32).
   - **`User/main.c`** (ASCII, CRLF): PA5 como salida push-pull (el axón), PA6 como entrada con pull-down y EXTI6 por flanco de subida (la dendrita), `EXTI9_5_IRQHandler` con el atributo de WCH, `volatile` y el borrado del flag, y el flag borrado también antes de habilitar el PFIC (la lección del UIF del CLK v3). PA0 cambia con cada *spike* recibido (LED1). `imprimir_config()` muestra `GPIOA_CFGLR` (`MODE`/`CNF` de PA5 y PA6), `OUTDR.ODR6`, `AFIO_EXTICR2.EXTI6` y los bits de la línea 6 de EXTI, con la técnica del v1a [L10, pág. 101–103 y 145]. Las perillas de 1b y 1c son `#define` (l. 40–43); con `ANCHO_US = 0` no se llama a `Delay_Us`. `main()` espera `PERIODO_MS` antes de leer el contador, para que la interrupción ya haya contado el pulso más corto.
   - **Compila sin avisos con `make`.** Con `-Wall` solo aparecen los dos avisos de formato de las líneas de la plantilla de WCH (`SystemClk` y `ChipID`), como en todos los proyectos. La variante con las tres perillas cambiadas (0 µs, flotante, los dos flancos) también compila. Al final, `make clean`.
   - **No se probó en la placa:** el WCH-LinkE no estaba conectado (`lsusb` sin `1a86:`).
5. Documentación: la guía NEU (versión de referencia, mapa de etapas y *Para comparar* de la etapa 1), el README de `claude/NEU_projects`, el README principal, `CLAUDE.md` y `docs/referencias.md` (L10 y L11).

### Decisiones
- **Modo tutoría:** una versión por vez, con archivo y línea en cada fragmento, y avanzando solo con "siguiente código" (guardado en la memoria de Claude).
- **El orden de NEU se mantiene:** las etapas 1 a 3 son con una placa, y las dos placas se conectan en la etapa 4, cuyo código (A emite con TIM2, B captura con TIM3) sale de la etapa 2. La segunda placa se puede usar desde ya para caracterizarla: flashear el CLK v1a (su `HSICAL`) y el v3 (su error, ε_B).
- **En NEU, Claude escribe primero su versión** y el usuario la suya después (pedido del usuario). Queda anotado en `CLAUDE.md` y en la guía.

### Pendientes
- [ ] Probar `NEU_CH32V203K8T_v1` en la placa, con el jumper PA5 → PA6: emitidos = recibidos, y las perillas de 1b (el pulso más corto) y 1c.
- [ ] El usuario crea su `firmware/manual/NEU_projects/NEU_CH32V203K8T_v1` con el asistente y escribe su versión.
- [ ] Definir dónde va el respaldo de las versiones del usuario de NEU, que chocaría con las carpetas de referencia de Claude.
- [ ] Opcional: repasar los v4 a v6 del CLK, y las preguntas pendientes del v1c al v3.
- [ ] Opcional: caracterizar la segunda placa con el CLK v1a y el v3.

## 2026-10-06 — Las dos placas conectadas; NEU etapa 1 del usuario (código de Claude) flasheada

**Objetivo:** el usuario creó `firmware/manual/NEU_projects/NEU_CH32V203K8T_v1` con el asistente de MRS2 y pidió que Claude escribiera el código, comentado, y el `Makefile`. También conectó las dos placas al PC y pidió revisar las conexiones y probar lo que se pudiera.

### Qué se hizo
1. **El proyecto del usuario** es la plantilla del asistente sin cambios (`Core/` a `User/` idénticos al zip del SDK). Esta versión de MRS2 genera un `.wvproj` de 12 KB, no vacío. Nombre interno correcto en `.project`, `.template` y `.launch`.
   - **Reloj desde el HSI:** l. 25 comentada y l. 32 activa de `User/system_ch32v20x.c`, con `sed` de línea completa (CRLF intacto).
   - **`User/main.c`** (ASCII, CRLF), a pedido explícito del usuario: la misma lógica que la versión de referencia de Claude, pero con un comentario en cada paso, pensado para estudiar (qué registro escribe cada función de la biblioteca, con la página del RM; por qué `volatile`; por qué el flag se borra en dos lugares; qué hace el `#if`). Se corrigieron dos citas antes de escribirlo: `OUTDR` está en la pág. 146 y `BSHR`/`BCR` en la 147; el lazo de los manejadores por defecto está en las l. 199–200 del arranque.
   - **`Makefile`:** el de siempre, más una variable `LINK` (abajo). El mismo cambio se hizo en el de `claude/NEU_projects/NEU_CH32V203K8T_v1`. Compila sin avisos; el `.text` mide igual que la referencia (9460 bytes).
2. **Dos WCH-LinkE conectados** (`lsusb`: dos `1a86:8010`, en un hub), con números de serie `6A578F06EFF4` (`ttyACM0`) y `77568F06FCF3` (`ttyACM1`), según `/dev/serial/by-id/`.
   - **Elegir el Link en OpenOCD:** `wlink_set_index` (encontrado con `strings` en el binario de WCH) **no** cambió de Link: con los índices 0, 1 y 2, y también antes del `.cfg`, se leyó siempre el mismo chip. **`adapter serial <serie>` sí** [L4].
   - **Identificar cada placa:** a través de cada Link se leyó el ID único del chip (`0x1FFFF7E8`, ESIG [L10, pág. 600]) y `RCC_CTLR`. La placa A, la de todo el estudio del CLK (`device id 0x1b21abcd` en `docs/hardware.md`), está en el Link `6A57…`, con `HSICAL` = 110. La placa B, la nueva, está en el `7756…`, con **`HSICAL` = 190**. Sin `adapter serial`, OpenOCD toma el de la placa B.
   - **`Makefile`:** `LINK ?=` y, si tiene valor, `-c "adapter serial $(LINK)"` antes de `init` en `make flash`. Uso: `make flash LINK=6A578F06EFF4`. Sin `LINK`, funciona como antes.
3. **NEU etapa 1 en las dos placas** (`make flash LINK=…`, leyendo cada puerto desde antes de flashear):
   - Los registros quedaron como se esperaba en las dos: `GPIOA_CFGLR = 0x48344443` (PA5: `MODE` 3, `CNF` 0; PA6: `MODE` 0, `CNF` 2; PA0: salida), `OUTDR.ODR6` = 0 (pull-down), `AFIO_EXTICR2.EXTI6` = 0 (puerto A), y la línea 6 con `INTENR` = 1, `RTENR` = 1 y `FTENR` = 0.
   - **`recibidos` = 0 en las dos** durante 12 *spikes*: ninguna placa tiene el jumper PA5 → PA6. Coincide con la fila "1c sin jumper, con pull-down" de la guía. Falta la prueba con el jumper.
4. **El HSI de cada placa contra su propio cristal** (`claude/CLK_projects/CLK_CH32V203K8T_v3`, flasheado en las dos con `OPENOCD='openocd-mrs2-riscv -c "adapter serial …"'`):
   - **Placa A:** de 7858 a 7861 tics por ventana. El promedio de 37 ventanas es **7 951 982 Hz → −0,60 %**, más lento que el −0,49 % del 2026-10-04 y el −0,55 % del 2026-10-02: sigue la deriva entre días. Además se va frenando de a poco durante la corrida (−0,59 → −0,60 %).
   - **Placa B:** **8 000 000 Hz exactos**: 36 ventanas que alternan 7813/7812 sin repetirse (18 s, desvío 0), con el trim de fábrica (16). 💡 Muy probablemente el HSI de la placa B está **enganchado** a su cristal ya en el trim 16, como el trim 18 de la placa A (paso 11 de la guía de conceptos). No está comprobado. Consecuencia: el ε_B de la etapa 4a no se puede sacar del v3, porque con el cristal encendido no se ve el HSI libre de B.
   - Al final se volvió a flashear la NEU v1 en las dos placas, y `make clean` en los dos proyectos.
5. **Documentación:** `docs/hardware.md` (sección *Dos placas*), `docs/instalacion/` (fila 16; Linux §13 ✅, Windows §12 ⚠️), la guía NEU (montaje, estado de la etapa 1 y lo medido en 4a), la guía de conceptos (la placa B en el paso 11), los README, `CLAUDE.md` (`LINK` en el `Makefile`; el usuario también puede pedirle a Claude su versión) y `docs/referencias.md` (L4 y L10).

### Decisiones
- **Nombres de las placas:** A = la del CLK (Link `6A578F06EFF4`) y B = la nueva (Link `77568F06FCF3`). Para los puertos se usan las rutas de `/dev/serial/by-id/`, porque `ttyACM0/1` pueden cambiar de orden.

### Pendientes
- [ ] Poner el jumper PA5 → PA6 (en la placa A, que además tiene el jumper del LED1 en PA0) y comprobar que recibidos = emitidos; después, las perillas de 1b y 1c.
- [ ] Medir el HSI de la placa B **libre** (con el cristal apagado): con el LSI como regla (el método del CLK v6) o con la otra placa (etapa 4).
- [ ] Sigue pendiente dónde va el respaldo de las versiones del usuario de NEU.

### Primer *spike* entre las dos placas (mismo día)
- El usuario conectó un cable del **PA5 de la placa B al PA6 de la placa A** (directo, sin resistor ni GND propio; el GND se comparte por el USB del hub). Primero lo describió al revés, y lo corrigió en el mensaje siguiente; los datos coinciden con la versión corregida.
- Con la NEU v1 en las dos placas, se leyeron los dos puertos a la vez durante 12 s: en la **placa A**, `recibidos` sube **de a 1 por segundo** (de 131 a 141, mientras `emitidos` va de 450 a 460), y en la **placa B** sigue en 0, porque su PA6 no tiene cable. **Los *spikes* de B llegan a A**: la EXTI6 de A los cuenta uno por uno.
- `docs/hardware.md` describe el cableado. Pendiente: agregar el resistor de 1 kΩ y un GND explícito, como pide la guía.

### Etapa 1a con el lazo en la placa A (mismo día)
- El usuario sacó el cable B → A y puso un jumper entre el **PA5 y el PA6 de la placa A**. Claude reinició la placa por OpenOCD (`adapter serial 6A578F06EFF4`, `halt` y `wlink_reset_resume`) y leyó el puerto: **`recibidos` = `emitidos` en todas las líneas, de 1 a 14**. Es la etapa 1a ✅.
- La última línea antes del reinicio decía `851 514`: los recibidos acumulados de los *spikes* de B, más los propios desde que se puso el jumper.
- Falta que el usuario confirme a la vista que el LED1 cambia de estado una vez por segundo.


## 2026-12-02 — La documentación dice solo "Linux"

**Objetivo:** el usuario pidió que el repo no nombre la distribución de Linux que se usa: basta con decir que el trabajo se hizo en Linux. Él mismo empezó por el README, desde la web de GitHub (commit `04ba863`).

### Qué se hizo
1. `git pull` del commit del usuario.
2. **Revisión de todos los archivos versionados, uno por uno:** el texto (`git grep -i`), los nombres de archivo, el texto de los PDF (`pdftotext`) y las 6 fotos.
3. **Guía de Linux:** se renombró a `docs/instalacion/linux.md` (el nombre anterior incluía la distribución) y se corrigieron todos los enlaces, también los de las entradas anteriores de esta bitácora. Las anclas de las secciones no cambian.
4. **Textos:** los títulos y encabezados de tabla dicen "🐧 Linux"; las frases del tipo "viene con la distribución" pasaron a "ya estaba instalado en el sistema"; en los 21 `Makefile` cambió solo el comentario de la rama de Linux (`# Linux: AUR package …`), sin tocar las reglas.
5. **Esquema lógico:** `generar_esquema.py` (la lámina 1 dice "PC · Linux", y también la página de notas). Al regenerarlo, solo cambiaron `L1_montaje.svg` y el PDF; las otras láminas salieron idénticas.
6. **Fotos:** las de las placas no muestran el sistema. En `2026-09-26_01-puesto-de-trabajo.jpeg`, el monitor muestra la terminal y MRS2 sin el nombre; el notebook muestra el README de GitHub de ese día, pero a la resolución de la foto el texto es ilegible. No se modificó.
7. Los comandos de paquetes (AUR, `yay`, `pacman`) se mantienen, porque son los pasos que se usaron.

### Decisiones
- **En el repo se dice solo "Linux".** Quedó como regla en `CLAUDE.md`.
- **El historial de git no se reescribió.** Los mensajes de 4 commits antiguos y el contenido de las versiones anteriores todavía nombran la distribución; cambiarlos exigiría reescribir el historial y hacer `push --force`.

### Pendientes
- [ ] Decidir si se reescribe el historial de git (ver *Decisiones*).

## 2026-12-02 — Registro de horas y carta Gantt (`docs/registro_horas.md`)

**Objetivo:** el usuario pidió una bitácora corta de lo realizado, con las horas por semana y el avance parte por parte en una carta Gantt, y una forma de seguir registrando.

### Qué se hizo
1. **Fuentes de tiempo revisadas:** ActivityWatch (local, desde el 2026-10-03 a las 18:21), los 53 commits del repo, el temporizador de sesiones del usuario y las conversaciones de Claude Code. Estas últimas no sirven para septiembre y octubre, porque Claude Code borra las de más de 30 días.
2. **`docs/registro_horas.py`** (Python 3, solo biblioteca estándar). Clasifica las ventanas de ActivityWatch por su título en desarrollo (MRS2, PDF del CH32, el repo, las conversaciones de Claude Code sobre el proyecto) e investigación (papers y videos de computación neuromórfica y RTC). Une esa evidencia con los commits (30 min antes de cada uno) y con dos anotaciones de esta bitácora en bloques de trabajo, que se cortan tras 30 min sin actividad del proyecto.
   - Da dos cifras por día: **sesión** (duración de los bloques) y **activo frente al PC** (solo ActivityWatch, un mínimo).
   - Cada jornada va de 06:00 a 06:00, para que la madrugada cuente en el día en que empezó.
   - Una ventana vista menos de 1 minuto no alarga la sesión. Sin esto, un Alt+Tab por el PDF del esquema alargaba los bloques de la tarde del 2-dic.
   - Escribe las tablas y la carta Gantt (Mermaid) en `docs/registro_horas.md`, entre marcadores; lo demás de ese archivo se escribe a mano. Las partes del proyecto se editan en la lista `PARTES` del script.
3. **Resultado al 2026-12-02:** 29 h de sesión en 9 días (11 h 42 min medidas frente al PC desde el 3-oct), casi todo entre el 25-sep y el 6-oct. Entre el 12-oct y el 29-nov hubo 7 semanas casi sin avance.
4. **Página para presentarlo:** un dashboard privado en claude.ai con las mismas cifras, el gráfico por semana, la carta Gantt y las tablas. No forma parte del repo.

### Decisiones
- Los días anteriores al 3-oct quedan como **estimados**, sin rellenar huecos que no estén respaldados. El 2-oct, por ejemplo, queda en 1 h, aunque los archivos de RelojHSI muestran trabajo hasta las 17:59.
- Las terminales tituladas solo "Claude Code" no se cuentan, porque no dicen de qué proyecto son. Eso subestima algo los días del 3 al 6 de octubre.

### Pendientes
- [ ] Correr `python3 docs/registro_horas.py` al final de cada semana, con ActivityWatch encendido.

## 2026-12-03 — Conexión entre las dos placas en los dos sentidos

**Objetivo:** probar el cableado entre las placas que armó el usuario (PA5 ↔ PA6 en los dos sentidos, GND común y resistores en serie) y dejar anotadas las interrupciones del proyecto. Se trabajó por voz, con Jarvis.

### Qué se hizo
1. **Los resistores.** Los dos son café-rojo-rojo-rojo: 1,2 kΩ, 2 %. Sirven en lugar del de 1 kΩ de la guía: con 3,3 V, un choque entre dos salidas queda en ~2,75 mA, y con el pull-down interno de 30 a 50 kΩ [DS, pág. 49] a PA6 llegan ~3,2 V.
2. **Prueba con el firmware de la etapa 1.** Se compiló `NEU_CH32V203K8T_v1` en una copia aparte, para no mezclar sus `obj/` con los de MRS2, y se flasheó en las dos placas (`make flash LINK=<serie>`). Cada una emite un *spike* por segundo por PA5 y cuenta los que llegan a PA6. Primer resultado: **0 recibidos en las dos**.
3. **Diagnóstico con el depurador.** Se abrieron dos OpenOCD a la vez, uno por WCH-LinkE, con el puerto Tcl en 6666 y 6667. Con todos los pines libres como entrada con pull-down, se puso en alto un pin a la vez en una placa y se leyó `GPIOx_INDR` de la otra [RM, pág. 147]:
   - En la placa A, el cable estaba en **PB5** (header P2) en vez de PA5 (header P1). Ocupan la misma posición en los dos headers: fila 6, a la izquierda.
   - El cable de vuelta, PA5 de B → PA6 de A, no hacía contacto con ningún pin de A.
4. **Arreglos del usuario y nueva prueba.** Primero movió el cable de A a PA5, y B empezó a contar un *spike* por segundo. Después revisó el cable de vuelta, y A también. En 7 lecturas seguidas, cada placa sumó exactamente uno por cada *spike* de la otra.
5. **Notas para el avance:** `docs/pendiente_avance_2026-12-03.md`, con las interrupciones del proyecto (hoy solo EXTI9_5, n.º 39; TIM2 y TIM3 llegan desde la etapa 2) y el detalle de las pruebas. El cableado nuevo quedó en `docs/hardware.md`.

### Problemas
- Después de usar el depurador, las salidas serie se veían con basura. Se arregló volviendo a flashear las dos placas.
- Al cerrar los OpenOCD, uno siguió con la interfaz USB tomada (`claim interface failed`), porque `pgrep openocd-mrs2` no encuentra el proceso real (`openocd`). Además, el primer flash de A después de eso falló al verificar; al repetirlo quedó bien.

### Decisiones
- La conexión en los dos sentidos queda armada desde ya, aunque las etapas 4 y 5 solo usan A → B. Se necesita recién en la etapa 6.

### Pendientes
- [ ] NEU etapas 1b y 1c, con el jumper PA5 → PA6 en una sola placa o usando la otra placa como emisor.
- [ ] Revisar con el usuario, en MRS2, el código de la etapa 1 que hace la comunicación.
- [ ] Pasar `docs/pendiente_avance_2026-12-03.md` al avance.

## 2026-12-04 — Guía para escribir a mano la comunicación entre placas, y F8 con dos WCH-LinkE

**Objetivo:** que el usuario escriba él mismo, en MRS2, el código de la etapa 1 que comunica las dos placas, con un registro de pantallazos y explicaciones. Se trabajó por voz, con Jarvis.

### Qué se hizo
1. **Guía paso a paso:** `docs/paso_a_paso_comunicacion_placas.md`. Tiene 8 pasos: proyecto nuevo, reloj HSI, perillas, axón, dendrita con EXTI, el mismo programa en B, experimentos y cierre. Cada paso tiene qué hacer, por qué (con páginas del RM), cómo comprobarlo, el nombre del pantallazo y un espacio para la explicación del usuario. No trae el código hecho. Mientras el usuario escribe su versión en A, la placa B sigue con la versión de Claude y hace de instrumento. Los pantallazos van en `docs/img/paso_a_paso/`.
2. **El usuario creó su proyecto** con el asistente de MRS2: `firmware/manual/NEU_projects/CH32V203K8T/`, con el nombre por defecto. La plantilla compila.
3. **F8 con dos WCH-LinkE conectados:** MRS2 no deja elegir cuál usar. F8 llama a `MRSFunc_FlashOperation()` de `libmcuupdate.so`, que no recibe número de Link ni de serie y abre el primer WCH-Link que encuentra en el USB. Las formas seguras quedaron en la guía: desconectar el USB del otro Link, o `make flash LINK=<serie>`. Sin probar: agregar `-c "adapter serial <serie>"` a las opciones de OpenOCD de la depuración de cada proyecto.
4. **`NEU_CH32V203K8T_v1` salió de `manual/`:** el código lo escribió Claude, así que, a pedido del usuario, el proyecto se movió a `firmware/claude/NEU_projects/NEU_CH32V203K8T_v1_comentado/`. Es el que está grabado en las dos placas. Tiene el mismo código que la referencia `claude/NEU_projects/NEU_CH32V203K8T_v1` (comparados sin comentarios) y solo trae más comentarios. Se actualizaron las rutas en `GUIA.md`, `CLAUDE.md`, `docs/hardware.md`, las notas del avance y el estado local de MRS2 (`.mrs/`).

### Pendientes
- [ ] El usuario sigue la guía desde el paso 2 y completa sus explicaciones.
- [ ] El pantallazo `01a-asistente.png` (el que llegó muestra el árbol y el build, y quedó como `01b`).

## 2026-12-04 — Cambio de rumbo: comunicación entre chips por I2C, un maestro y M esclavos

**Objetivo:** reemplazar la conexión PA5 → PA6 entre placas por un bus I2C con un maestro y esclavos, ampliable a M esclavos, con un reloj que solo aparece cuando hay un evento en un esclavo (propuesta del profesor). Se trabajó por voz, con Jarvis.

### Qué se hizo
1. Se abrieron `docs/registro_horas.pdf`, el repo en GitHub y el proyecto en MRS2. `git pull`: el repo ya estaba al día.
2. **Propuesta:** `docs/propuesta_i2c_maestro_esclavos.md`. En I2C el esclavo no puede iniciar una transferencia, porque SCL lo genera siempre el maestro [RM, pág. 312]. Para que el reloj aparezca solo con un evento, el esclavo avisa bajando la línea **SMBA** (colector abierto, compartida por todos los esclavos) y el maestro recién entonces genera SCL y lee el evento [RM, págs. 311, 318, 320 y 324]. Para saber quién avisó: sondeo o ARA (`0x0C`).
3. **Pines del LQFP32:** SCL = PB6, SDA = PB7 y SMBA = PB5, los tres en el header P2 [DS, pág. 26]. Los ejemplos I2C de WCH [L13] usan el remap PB8/PB9, y PB9 no existe en el LQFP32. Tampoco hay I2C2 (PB10/PB11 no existen en este encapsulado [DS, pág. 24]).

### Decisiones
- La guía `docs/paso_a_paso_comunicacion_placas.md` queda en pausa. `NEU_CH32V203K8T_v1` sigue como versión cerrada de referencia.
- El tema nuevo iría en `firmware/<autor>/I2C_projects/`, con versiones v1 (I2C básico) a v5 (M esclavos). Un solo programa para todos los chips: el rol y la dirección se eligen al compilar.

### Pendientes
- [ ] El usuario aprueba la propuesta o la ajusta con el profesor: SMBA o solo dos hilos, velocidad, quién escribe primero la v1.
- [ ] Recablear: PB6, PB7 y PB5 entre las placas, GND y tres *pull-ups* a 3V3 en la placa A.
- [x] Commit y push de la propuesta y esta entrada (hecho al cierre del 2026-12-04, sin `obj/` ni `.mrs/`).

### Plan para la próxima sesión
1. **Repaso:** qué es *open-drain* y por qué el bus necesita *pull-ups* externos (agregado a la propuesta, sección *Hardware*) [RM, pág. 134; DS, pág. 51].
2. **Decidir con el profesor:** aviso por SMBA (tres hilos + GND) o solo SCL/SDA con el maestro sondeando; 100 o 400 kHz.
3. **Recablear:** sacar los cables PA5 ↔ PA6. Unir PB6 ↔ PB6 (SCL), PB7 ↔ PB7 (SDA), PB5 ↔ PB5 (SMBA) y GND. Poner tres *pull-ups* de 1,2 kΩ a 3V3, solo en la placa A.
4. **Crear `I2C_projects` y la v1:** I2C básico, el maestro (A) escribe un byte al esclavo (B) y lo vuelve a leer. SCL y SDA en `GPIO_Mode_AF_OD`, PB6/PB7 sin remap. Definir quién escribe primero la v1.
5. ~~Hacer el commit y el push pendientes.~~ Hecho el 2026-12-04.
