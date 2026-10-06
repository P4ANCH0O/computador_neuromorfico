# Instalación del entorno: Omarchy/Arch y Windows en paralelo

Cada paso tiene su versión para los dos sistemas. Las guías completas son:
- 🐧 [linux-omarchy.md](linux-omarchy.md): verificada en Omarchy el 2026-09-26
- 🪟 [windows.md](windows.md): ⚠️ sin verificar, armada desde la documentación oficial

**Estado:** ✅ verificado · ⚠️ sin verificar · ❌ falló (ver bitácora)

| # | Paso | 🐧 Omarchy / Arch | Estado | 🪟 Windows | Estado |
|---|---|---|---|---|---|
| 1 | IDE MounRiver Studio II | `yay -S mounriverstudio-bin` (con el workaround del 429 de IPFS) | ✅ | Instalador `.exe` desde mounriver.com | ⚠️ |
| 2 | Toolchain RISC-V GCC8 | `yay -S mounriver-studio-toolchain-riscv-gcc-bin` → `/opt/wch/…` | ✅ | Incluido en el instalador del IDE | ⚠️ |
| 3 | Acceso USB al WCH-LinkE | Reglas udev del paquete + `usermod -aG uucp` | ✅ | Driver WCH del instalador | ⚠️ |
| 4 | Puerto serie del Link | `/dev/ttyACM0` (grupo `uucp`); `printf` leído a 115200 | ✅ | `COMx` (driver CDC de Windows 10/11) | ⚠️ |
| 5 | Modo RISC-V del Link | Botón ModeS (el IDE también puede) | ✅ | IDE (*Target Mode*), WCH-LinkUtility o botón ModeS | ⚠️ |
| 6 | Verificar el Link | `lsusb -d 1a86:` → `8010` | ✅ | Administrador de dispositivos → `WCH-Link` | ⚠️ |
| 7 | Compilar por CLI | `make` | ✅ | `make` en Git Bash | ⚠️ |
| 8 | Flashear por CLI | `make flash` (`openocd-mrs2-riscv`) | ✅ | `make flash` (`openocd.exe` del IDE) | ⚠️ |
| 9 | Compilar y flashear desde el IDE | F7 (*Build Project*) / F8 (*Flash Download*); el resultado sale en *Output* → *Download Output* (ver linux-omarchy.md §8) | ✅ | *Build* / *Download* | ⚠️ |
| 10 | Monitor de puerto serie (leer mensajes UART) | `picocom` / `screen` (repos oficiales, `sudo pacman -S picocom screen`) | ✅ | Sin equivalente nativo; usar PuTTY u otro programa de terminal serie sobre `COMx` (ya descrito en windows.md §6) | ⚠️ |
| 11 | Monitor serie y terminal **dentro** de MRS2 | No hay menú *Terminal*: `Ctrl+Shift+P` → `open serial terminal` → `/dev/ttyACM0` (ver linux-omarchy.md §8) | ✅ | Igual, con el puerto `COMx` (ver windows.md §7) | ⚠️ |
| 12 | Dibujar el esquema lógico (schemdraw) y pasarlo a PDF (Chromium) | `python3 -m venv ~/.venvs/esquema` + `pip install schemdraw` (o `sudo pacman -S python-schemdraw`); Chromium viene con Omarchy (ver linux-omarchy.md §9) | ✅ | `py -m pip install schemdraw` + Chrome o Edge (ver windows.md §8) | ⚠️ |
| 13 | Depurar por terminal (OpenOCD como servidor + GDB) | `openocd-mrs2-riscv` en una terminal y `riscv-none-embed-gdb` del toolchain en otra; guion de ejemplo en `firmware/claude/CLK_projects/CLK_CH32V203K8T_v1c/depurar_1c.gdb` (ver linux-omarchy.md §10) | ✅ | `openocd.exe -f wch-riscv.cfg` del IDE y `riscv-none-embed-gdb.exe` del toolchain del IDE (ver windows.md §9) | ⚠️ |
| 14 | Simular la neurona LIF de la guía NEU (Python, sin bibliotecas extra) | `python3 firmware/claude/NEU_projects/sim_lif.py` (Python 3 viene con Omarchy; ver linux-omarchy.md §11) | ✅ | `py firmware\claude\NEU_projects\sim_lif.py` con Python 3 de python.org o de la Microsoft Store (ver windows.md §10) | ⚠️ |
| 15 | Armar los PDF del recopilatorio de relojes y del glosario de siglas (pypdf + reportlab + cryptography, pdftotext y Chromium) | `~/.venvs/esquema/bin/pip install pypdf reportlab cryptography` y `~/.venvs/esquema/bin/python firmware/claude/NEU_projects/recopilatorio/generar_recopilatorio.py` (ver linux-omarchy.md §12) | ✅ | `py -m pip install pypdf reportlab cryptography`, poppler para `pdftotext` y Chrome o Edge (ver windows.md §11) | ⚠️ |
| 16 | Dos WCH-LinkE conectados a la vez: elegir cuál flashear | Ver el número de serie de cada Link en `/dev/serial/by-id/` y `make flash LINK=<serie>` (el `Makefile` de las versiones NEU agrega `-c "adapter serial <serie>"` a OpenOCD; ver linux-omarchy.md §13) | ✅ | Igual en Git Bash: `make flash LINK=<serie>`; el número de serie del Link en Windows: `‹por confirmar›` (ver windows.md §12) | ⚠️ |

## Diferencias clave

| Tema | 🐧 Omarchy / Arch | 🪟 Windows |
|---|---|---|
| Permisos USB | udev + grupo `uucp` | driver (sin permisos extra) |
| Cambiar el modo del Link sin botón | solo desde el IDE (OpenOCD no puede) | IDE o WCH-LinkUtility |
| Rutas del SDK de WCH | `/usr/share/MRS2/…/resources/linux/components/WCH/` | `‹instalación›\…\resources\win32\components\WCH\` (por confirmar) |
| Finales de línea | los archivos de WCH vienen en CRLF; mantenerlos así | nativo |
| Monitor de puerto serie | `picocom`/`screen` (paquetes oficiales, `pacman`, no AUR) o el monitor de MRS2 (`open serial terminal`) | PuTTY / monitor del IDE (Arduino, MRS2) |
