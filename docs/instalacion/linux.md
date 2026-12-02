# Entorno en Linux

Guía reproducible. Probada el 2026-09-26 con `yay v13.0.1`.

## 1. Paquetes

| Paquete AUR | Versión | Qué instala |
|---|---|---|
| `mounriverstudio-bin` | 250-3 (MRS2 2.5.0) | IDE en `/usr/share/MRS2`, reglas udev, wrappers `openocd-mrs2-riscv` / `openocd-mrs2-arm`, lanzador `mounriverstudio` |
| `mounriver-studio-toolchain-riscv-gcc-bin` | 240-6 | GCC8 de WCH (`riscv-none-embed-gcc`) en `/opt/wch/mounriver-studio-toolchain-riscv-gcc/bin` |

Además se instalaron de los repos oficiales: `usbutils` (para `lsusb`) y `jdk-openjdk` (proveedor de `java-runtime`, que exige el IDE).

## 2. Particularidad de los PKGBUILD: dummy en IPFS

Los dos PKGBUILD (`mounriverstudio-bin` y el pkgbase `mounriver-studio-toolchain-bin`) declaran como `source` un archivo **vacío** alojado en IPFS:

```
source=('https://ipfs.io/ipfs/QmbFMke1KXqnYyBBWxB74N4c5SBnJMVAiMNRcGu6x1AwQH')
sha256sums=('e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')  # sha256 de un archivo vacío
```

Solo existe para pasar las validaciones de `makepkg`. El software real se descarga en `prepare()` desde la API de MounRiver, con URLs firmadas de corta duración.

**Problema:** `ipfs.io` responde **HTTP 429** (rate limit), y entonces falla la descarga.

**Solución:** crear el archivo vacío a mano en la carpeta de build de yay, *después* de que yay haya clonado el repo:

```bash
cd ~/.cache/yay
for p in mounriverstudio-bin mounriver-studio-toolchain-bin; do
  [ -d "$p/.git" ] || yay -G "$p"
  : > "$p/QmbFMke1KXqnYyBBWxB74N4c5SBnJMVAiMNRcGu6x1AwQH"
done
```

`makepkg` muestra `Found QmbFMke…` → `sha256 … Passed` y continúa directo al `prepare()`.

> ⚠️ Cuando yay pregunte `Packages to cleanBuild?`, responde **N**. Un clean build borra la carpeta y se pierde el archivo dummy.

`mounriver-studio-toolchain-riscv-gcc-bin` es un *split package*: se compila todo el pkgbase (GCC8, GCC12, GCC15, ARM y OpenOCD, unos 400 MB comprimidos), pero solo se instala el paquete que pediste.

## 3. Instalación

```bash
yay -S mounriverstudio-bin mounriver-studio-toolchain-riscv-gcc-bin usbutils
```

Respuestas a los prompts:

| Prompt | Respuesta | Por qué |
|---|---|---|
| `Packages to cleanBuild?` | `N` | conserva el dummy |
| `Diffs to show?` | `N` | PKGBUILDs ya revisados |
| proveedor `java-runtime` | Enter (default) | el IDE necesita Java |
| `Proceed with installation?` | `Y` | |

> En esta sesión los paquetes se precompilaron con `makepkg -d` en `~/.cache/yay/<pkg>` (sin sudo), y yay mostró `already made -- skipping build`. Aun así, yay vuelve a ejecutar `prepare()` y descarga de nuevo, lo cual es normal.

## 4. Permisos USB (udev) y grupo

El paquete instala:
- `/usr/lib/udev/rules.d/60-openocd-mrs2.rules`: `1a86:8010/8011/8012` con `GROUP="uucp"` y `TAG+="uaccess"`. **Esta es la que funciona.**
- `/usr/lib/udev/rules.d/50-mrs2.rules`: tiene un bug de origen (`ATTR{idVendor}="1a86"` con un solo `=`), pero no afecta porque la regla 60 cubre los mismos dispositivos.

Agregar el usuario al grupo `uucp`, que también da acceso a `/dev/ttyACM*` (puerto serie del Link y de las placas Arduino/ESP32):

```bash
sudo usermod -aG uucp $USER    # se aplica desde el próximo inicio de sesión
```

Verificación:

```bash
lsusb -d 1a86:                      # → 1a86:8010 QinHeng Electronics WCH-Link
ls -l /dev/bus/usb/BBB/DDD          # → crw-rw-rw-+ root uucp
getent group uucp                   # → uucp:x:984:fjmm
```

## 5. Modo del WCH-LinkE

El WCH-LinkE puede venir en **modo ARM/DAP** (`1a86:8012`, LED azul encendido). Para CH32V (RISC-V) necesita **modo RISC-V** (`1a86:8010`, LED azul apagado).

- **Botón:** desconectar el Link, mantener presionado **ModeS**, conectarlo al USB y soltar. En la carcasa transparente el botón queda adentro, así que hay que abrirla (sale a presión).
- El OpenOCD de WCH **no** tiene un comando para cambiar el modo. MRS2 lo hace internamente (`mrsSetRVLinkMode` → `libmcuupdate.so`).

Con el Link en modo ARM, `openocd-mrs2-riscv` falla con `Error: open failed`.

## 6. Prueba rápida de conexión

```bash
openocd-mrs2-riscv -c init -c exit
# Esperado: "WCH-LinkE mode:RV version 2.18", "Examined RISC-V core; found 1 harts"
```

## 7. Monitor de puerto serie: `picocom` / `screen`

Para revisar por terminal los mensajes que llegan por UART (por ejemplo, confirmar que el firmware manda `led on` / `led off` al prender y apagar el LED) se usa `picocom` o `screen` sobre `/dev/ttyACM0`. Cualquiera de los dos sirve; con el grupo `uucp` del paso 4 alcanza, no hace falta `sudo` para abrirlos.

### Instalación

`picocom` y `screen` están en los repos **oficiales** de Arch (`extra`), no en AUR, así que se instalan con `pacman` y no con `yay` (regla del proyecto: AUR → `yay`, resto → `pacman`). Como `pacman -S` pide contraseña, este comando lo ejecuta el usuario:

```bash
sudo pacman -S picocom screen
```

### `picocom`: abrir y cerrar

Abrir (115200 baudios, mismo puerto y velocidad que usa el `printf` del firmware):

```bash
picocom -b 115200 /dev/ttyACM0
```

Los mensajes recibidos (`led on`, `led off`, etc.) se ven tal cual llegan por UART. Para salir, con la tecla de escape `C-a` (`Ctrl+A`) seguida de una función:

| Combinación | Efecto |
|---|---|
| `C-a` luego `C-x` | Sale y resetea el puerto serie a su configuración original (forma normal de cerrar) [L8] |
| `C-a` luego `C-q` | Sale sin resetear el puerto (deja las líneas de control como estaban) [L8] |

### `screen`: abrir y cerrar

Abrir (dispositivo y baudrate como argumentos):

```bash
screen /dev/ttyACM0 115200
```

`screen` no imprime un prompt propio: la salida de la placa aparece directamente en la pantalla. Para cerrar la sesión, la tecla de escape también es `C-a`:

| Combinación | Efecto |
|---|---|
| `C-a` luego `k`, y confirmar con `y` | Mata la ventana actual; si es la única (el caso típico acá), cierra `screen` por completo [L9] |
| `C-a` luego `d` | Solo la desengancha (*detach*), la sesión sigue viva en segundo plano |
| `screen -r` | Reengancha (*reattach*) una sesión desenganchada |
| `screen -X quit` (desde otra terminal, sin reengancharla) | Termina una sesión desenganchada sin volver a entrar a ella [L9] |

> Si `screen -r` avisa que hay más de una sesión, hay que indicar cuál con el prefijo `pid.tty.host` que lista `screen -ls`.

## 8. Dentro de MounRiver Studio II: compilar, flashear, monitor serie y terminal

Verificado el 2026-10-03 con el proyecto `firmware/manual/CLK_CH32V203K8T_v1a`, abierto directamente desde el repo.

### Compilar y flashear

- **F7** (*Build Project*) compila y **F8** (*Flash Download*) graba la placa por el WCH-LinkE.
- El resultado sale en el panel de abajo, pestaña **Output**. El desplegable de la derecha elige qué registro se ve: *Build Output*, *Debug Output* o *Download Output*. Un flasheo correcto termina con `Erase Finished`, `Program Finished`, `Verify Finished`, `Reset Finished` y `Operations Finished`.
- *Output* **no es una terminal**: es solo para leer, no se puede escribir en ella.

### Monitor serie (equivalente a `picocom`) ✅

MRS2 **no muestra el menú *Terminal*** (la barra tiene *File, Edit, Project, Debug, Tools, Flash, Window, Help*), y el atajo de VS Code ``Ctrl+Shift+` `` no hace nada con el teclado `latam`. Todo se abre desde la **paleta de comandos**:

1. `Ctrl+Shift+P` y escribir `terminal`.
2. Elegir **`open serial terminal`**.
3. En la lista de puertos, elegir **`/dev/ttyACM0  wch.cn`** (el puerto serie del WCH-LinkE). Los `/dev/ttyS*` son puertos del PC sin nada conectado.
4. Aparece una pestaña **Terminal** con `PORT: /dev/ttyACM0` y el mensaje `(/dev/ttyACM0) CONNECTED`. Al resetear o flashear se ve la salida del `printf` (115200 baudios). `‹por confirmar›` si el IDE pide la velocidad o usa 115200 por defecto: en la prueba la salida se leyó bien.

Cuidados:
- Solo un programa a la vez puede abrir `/dev/ttyACM0`: si `picocom` está abierto en otra terminal, hay que cerrarlo antes.
- La paleta también ofrece *Save the log of the current terminal* y *Stop saving the log…* para guardar lo recibido en un archivo. ⚠️ Sin probar.

### Terminal de comandos integrada ⚠️

MRS2 está construido sobre VS Code 1.80 y trae el componente de terminal (`node-pty`) [L14]. La paleta muestra **`Terminal: Create New Terminal`** (un shell dentro del IDE, en la carpeta del proyecto) y **`Open New External Terminal`** (`Ctrl+Shift+C`, abre un programa de terminal del sistema). ⚠️ Ninguna de las dos se probó todavía. Usar una terminal del sistema es equivalente.

## 9. Herramienta para el esquema lógico: schemdraw + Chromium

Verificado el 2026-10-04 al generar [`docs/esquema_logico/`](../esquema_logico/README.md).

- **schemdraw** ([github.com/cdelker/schemdraw](https://github.com/cdelker/schemdraw), MIT) dibuja esquemas y formas de onda desde Python [R19]. Está en el repo oficial (`python-schemdraw`, versión 0.19), pero instalarla con `pacman` pide `sudo`. Para no tocar el sistema se usó un entorno virtual con `pip`, que instaló la versión 0.23 desde PyPI:

  ```bash
  python3 -m venv ~/.venvs/esquema
  ~/.venvs/esquema/bin/pip install schemdraw
  ```

  Alternativa del sistema (la ejecuta el usuario): `sudo pacman -S python-schemdraw`.
- **Chromium** ya estaba instalado en el sistema. El script lo usa en modo sin ventana (`--headless --print-to-pdf`) para pasar el HTML a PDF.
- **Generar:** `~/.venvs/esquema/bin/python docs/esquema_logico/fuente/generar_esquema.py`.
- **Fuente de letra:** DejaVu Sans no está instalada en el sistema; el script usa `Liberation Sans` (instalada) con respaldos.

## 10. Depurar desde la terminal: OpenOCD + GDB

Verificado el 2026-10-04 con el paso 1c del estudio del reloj (`firmware/manual/CLK_CH32V203K8T_v1c`).

- **Servidor:** `openocd-mrs2-riscv`, el mismo que usa `make flash`, sin argumentos. Queda escuchando a GDB en el puerto 3333 (y a telnet en el 4444). Se cierra con `Ctrl+C`.
- **Cliente:** el GDB del toolchain, `/opt/wch/mounriver-studio-toolchain-riscv-gcc/bin/riscv-none-embed-gdb` (versión 8.3), desde la carpeta del proyecto:

  ```bash
  riscv-none-embed-gdb obj/CH32V203K8T6.elf
  (gdb) target extended-remote localhost:3333
  (gdb) monitor reset halt
  (gdb) flushregs
  (gdb) hbreak system_ch32v20x.c:900
  (gdb) continue
  ```

  Con `-q -batch -x guion.gdb`, corre un guion completo. Hay un ejemplo en `firmware/claude/CLK_projects/CLK_CH32V203K8T_v1c/depurar_1c.gdb`.
- **Para que el chip vuelva a correr solo** después de depurar: cerrar el servidor y ejecutar `openocd-mrs2-riscv -c init -c wlink_reset_resume -c exit`, que es el mismo final de `make flash`.

Cuidados (los cuatro se vieron en la sesión del 2026-10-04):
- **Después de `monitor reset halt` hay que hacer `flushregs`.** GDB no sabe que el monitor cambió el `pc` y sigue mostrando el valor viejo.
- **Terminar con `disconnect`, no con `detach`.** Con `detach`, este GDB 8.3 se cae al salir (`internal-error: inferior_thread(): Assertion 'tp' failed`). La caída es inofensiva, pero ensucia la salida.
- **Si GDB se corta con el programa corriendo, el breakpoint puede quedar escrito en la flash** como `c.ebreak` (`0x9002`). Pasó con dos direcciones del v1c: el chip, corriendo solo, caía en una excepción de breakpoint. Se detecta con `compare-sections .text` (debe decir `matched`) y se arregla con `make flash`.
- **No cerrar procesos con `pkill -f` ni `pgrep -f`.** Ese patrón también coincide con la línea de comandos de la propia shell que lo ejecuta. Es mejor buscar el PID por nombre (`ps -eo pid,comm`) y usar `kill <PID>`.

La depuración desde la GUI de MRS2 (breakpoint, *Step Over*, panel Watch) ⚠️ todavía no se probó.

## 11. Simulación de la neurona LIF (guía NEU)

Verificado el 2026-10-04 con Python 3.14 del sistema.

```bash
python3 firmware/claude/NEU_projects/sim_lif.py
```

Solo usa la biblioteca estándar (`math`, `heapq`, `bisect`): no hace falta un entorno virtual ni instalar paquetes. Imprime los valores esperados de las etapas 3, 5 y 6 de [`firmware/manual/NEU_projects/GUIA.md`](../../firmware/manual/NEU_projects/GUIA.md).

## 12. Recopilatorio PDF de los relojes (pypdf + reportlab)

Verificado el 2026-10-05. Arma `firmware/manual/NEU_projects/Recopilatorio_relojes_CH32V203K8T6.pdf` (30 páginas) a partir de los PDF de WCH y del esquema lógico.

- **Entorno:** el mismo venv del §9. El 2026-10-05 no existía, así que se creó de nuevo con todo lo necesario:

  ```bash
  python3 -m venv ~/.venvs/esquema
  ~/.venvs/esquema/bin/pip install schemdraw pypdf reportlab cryptography
  ```

  Versiones instaladas: pypdf 6.19.0, reportlab 5.0.1, cryptography 50.0.2 y schemdraw 0.23. `cryptography` hace falta porque los PDF de WCH vienen cifrados (AES, sin contraseña de usuario): sin ella, pypdf no los abre.
- **Herramientas del sistema:** `pdftotext` (poppler) para ubicar el texto que se resalta, Chromium para las páginas propias y la fuente Liberation Sans. Las tres ya estaban instaladas en el sistema.
- **Fuentes que lee:** `docs/CH32V203DS0-V2.8-EN.pdf`, `docs/CH32FV2x_V3xRM-V2.5-EN.pdf` y `docs/CH32V20x-Evaluation-Board-Reference-EN.pdf` (no están en git), `~/Downloads/CH32V20xEVT/EVT/PUB/CH32V20xSCH.pdf` (del paquete EVT) y el esquema lógico.
- **Generar**, desde la raíz del repo:

  ```bash
  ~/.venvs/esquema/bin/python firmware/claude/NEU_projects/recopilatorio/generar_recopilatorio.py
  ```
- **El glosario de siglas** (`firmware/manual/NEU_projects/Glosario_siglas_CH32V203K8T6.pdf`) usa el mismo venv, Chromium y Liberation Sans, pero no lee los PDF de WCH (los datos están en el script). Verificado el 2026-10-05:

  ```bash
  ~/.venvs/esquema/bin/python firmware/claude/NEU_projects/glosario/generar_glosario.py
  ```

## 13. Dos WCH-LinkE conectados a la vez

Verificado el 2026-10-06, con dos WCH-LinkE (firmware 2.18, modo RISC-V) en un hub USB, cada uno conectado a una placa.

- **Cada Link tiene su número de serie**, y Linux crea un puerto serie para cada uno. Los nombres estables están en `/dev/serial/by-id/`; los `ttyACM0`/`ttyACM1` pueden cambiar de orden al reconectar:

  ```bash
  ls -l /dev/serial/by-id/
  # usb-wch.cn_WCH-Link_6A578F06EFF4-if01 -> ../../ttyACM0
  # usb-wch.cn_WCH-Link_77568F06FCF3-if01 -> ../../ttyACM1
  ```
- **Elegir el Link en OpenOCD:** con `-c "adapter serial <serie>"`, antes de `init`. Sin eso, OpenOCD toma el primero que encuentra. `wlink_set_index`, el comando propio de WCH, **no** cambió de Link: con los índices 0, 1 y 2 se leyó siempre el mismo chip.

  ```bash
  openocd-mrs2-riscv -c "adapter serial 6A578F06EFF4" -c init -c halt -c "mdw 0x1FFFF7E8 3" -c wlink_reset_resume -c exit
  ```

  `0x1FFFF7E8` es el ID único del chip (`R32_ESIG_UNIID1` a `UNIID3` [L10, pág. 600]): sirve para saber qué placa está detrás de cada Link.
- **Con `make`:** el `Makefile` de las versiones NEU acepta `LINK`:

  ```bash
  make flash LINK=6A578F06EFF4
  ```

  Sin `LINK`, funciona como antes. En los proyectos que no tienen esa variable, se puede pasar el comando completo: `make flash OPENOCD='openocd-mrs2-riscv -c "adapter serial 6A578F06EFF4"'`.
- **Leer los dos puertos:** un `picocom` por placa, cada uno en su terminal, con la ruta de `/dev/serial/by-id/`.
