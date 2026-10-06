# Entorno en Windows

> ⚠️ **Estado: sin verificar.** Esta guía está armada a partir de la documentación oficial ([R5], [R12]). Todavía no se ha probado en un PC con Windows. Cuando se ejecute cada paso, cambia su estado en la tabla de [README.md](README.md), anota lo que pasó en la [bitácora](../bitacora.md) y reemplaza los `‹por confirmar›` por los valores reales.

## 1. MounRiver Studio II

1. Descarga el instalador para Windows desde <https://www.mounriver.com/> (sección *Download*) [R5].
2. Ejecútalo como administrador. El instalador incluye el IDE, los toolchains GCC8/12/15, el OpenOCD de WCH y los drivers del WCH-Link, así que **no hace falta instalar el toolchain aparte**, a diferencia de Linux.
3. Ruta de instalación: `‹por confirmar›`. Anótala aquí, porque el `Makefile` la necesita (§5).

## 2. Drivers del WCH-LinkE

- En modo RISC-V, el WCH-LinkE usa un driver de WCH que viene con MounRiver Studio. Después de instalar y conectar el Link, en el **Administrador de dispositivos** debería aparecer como `WCH-Link` sin signo de advertencia: `‹por confirmar›`.
- Puerto serie del Link (RX/TX): en Windows 10/11 aparece como un puerto **COMx** con el driver CDC de Windows. Solo Windows 7 necesita instalar un driver CDC aparte [R12, pág. 3].
- **Equivalente a los permisos udev de Linux:** en Windows no hay que hacer nada de esto; lo cubre el driver.

## 3. Modo del WCH-LinkE (RISC-V vs ARM)

El Link debe estar en **modo RISC-V**, con el LED azul apagado en reposo [R12, pág. 2]. En Windows hay tres formas de cambiarlo:

| Forma | Pasos |
|---|---|
| **MounRiver Studio** | Flecha junto al botón de descarga en la barra de herramientas → ventana de configuración de descarga → **Target Mode** → *Query* para ver el modo actual → elegir RISC-V → *Apply* |
| **WCH-LinkUtility** (solo Windows) [R13] | *Active WCH-Link mode* → *Get* → elegir el modo → *Set*. Mientras está abierto, ocupa el Link. |
| **Botón ModeS** | Igual que en Linux: mantenerlo presionado mientras se conecta el USB |

El Link recuerda el modo aunque se desconecte [R12, pág. 2].

## 4. Crear y compilar el proyecto desde el IDE

1. En MounRiver Studio, abre la carpeta `firmware\claude\Blink_CH32V203K8T\` del repo (los proyectos traen `.project`/`.cproject`).
2. Compila con *Build*. Debería salir `obj\CH32V203K8T6.hex`, con un tamaño cercano a text 8288 B.
3. Descarga con *Download*. Debería terminar en `Verify OK`.

## 5. Compilar desde la terminal (opcional, mismo `Makefile` que en Linux)

El `Makefile` detecta Windows (`OS=Windows_NT`) y busca el toolchain y OpenOCD que trae MounRiver Studio.

1. Necesitas `make` y una shell tipo Unix, porque el `Makefile` usa `rm -rf` y `mkdir -p`:
   - [Git for Windows](https://git-scm.com/download/win) (trae Git Bash), y
   - `make`: revisa si MounRiver Studio trae `make.exe` (`‹por confirmar›`); si no, instálalo con `winget install ezwinports.make`.
2. En Git Bash:
   ```bash
   cd firmware/claude/Blink_CH32V203K8T
   make
   make flash
   ```
3. Si MounRiver Studio no quedó en la ruta por defecto del `Makefile`, indica la ruta real:
   ```bash
   make MRS_WCH="C:/ruta/real/resources/app/resources/win32/components/WCH"
   ```

## 6. Puerto serie (`printf`)

Con PA9 conectado al RX del Link, abre el puerto `COMx` a 115200 baudios con cualquier terminal serie (PuTTY, el monitor serie del IDE de Arduino, o el del mismo MounRiver Studio).

## 7. Monitor de puerto serie: equivalente a `picocom` / `screen`

En 🐧 Omarchy, para revisar los mensajes UART (por ejemplo `led on` / `led off`) se usan `picocom` y `screen` (ver [linux-omarchy.md §7](linux-omarchy.md#7-monitor-de-puerto-serie-picocom--screen)). Son programas de terminal de Unix/Linux; **no tienen instalador nativo para Windows**, así que no se documentan acá como tal.

El equivalente en Windows es el mismo que ya está en el §6 de esta guía: abrir el `COMx` a 115200 baudios con **PuTTY** (modo *Serial*) o con el monitor serie del IDE de Arduino / MounRiver Studio. Cualquiera de esos muestra los mensajes recibidos igual que `picocom`/`screen` en Linux.

- ⚠️ Sin verificar en un PC con Windows real.
- **Monitor serie de MounRiver Studio II:** en Linux no está en los menús; se abre con `Ctrl+Shift+P` → `open serial terminal` → elegir el puerto (ver [linux-omarchy.md §8](linux-omarchy.md#8-dentro-de-mounriver-studio-ii-compilar-flashear-monitor-serie-y-terminal)). En Windows debería ser igual, eligiendo el `COMx` del WCH-LinkE. ⚠️ Verificado solo en Linux.
- `‹por confirmar›`: si se instala Git for Windows / MSYS2 (§5), en teoría trae o se le puede instalar `screen` vía `pacman` de MSYS2; no se probó ni hay fuente oficial citada para eso, así que no se recomienda como reemplazo mientras no se confirme.

## 8. Herramienta para el esquema lógico: schemdraw + Chrome o Edge

⚠️ Sin verificar en Windows. Pasos según la documentación de schemdraw [R19] y del script:

1. Python 3 desde [python.org](https://www.python.org/downloads/) o la Microsoft Store.
2. `py -m pip install schemdraw`
3. Chrome o Edge instalados. El script los busca en sus rutas habituales; si no los encuentra, hay que definir la variable `CHROME` con la ruta del ejecutable (`chrome.exe` o `msedge.exe`).
4. `py docs\esquema_logico\fuente\generar_esquema.py`

`‹por confirmar›`: que Edge acepte las mismas opciones de Chromium (`--headless --print-to-pdf`) en la versión instalada.

## 9. Depurar desde la terminal: OpenOCD + GDB

⚠️ Sin verificar en Windows. Es lo mismo que en [linux-omarchy.md §10](linux-omarchy.md#10-depurar-desde-la-terminal-openocd--gdb), con los programas que trae MounRiver Studio II:

- **Servidor:** el `openocd.exe` del IDE con su configuración, igual que en `make flash`. Usa las rutas del `Makefile`, en Git Bash:
  ```bash
  "$MRS_WCH/OpenOCD/OpenOCD/bin/openocd.exe" -f "$MRS_WCH/OpenOCD/OpenOCD/bin/wch-riscv.cfg"
  ```
  con `MRS_WCH` = `‹instalación›/resources/app/resources/win32/components/WCH` (`‹por confirmar›`, ver §5).
- **Cliente:** `riscv-none-embed-gdb.exe`, que debería estar en `$MRS_WCH/Toolchain/RISC-V Embedded GCC/bin/` junto al `gcc` que usa el `Makefile` (`‹por confirmar›`). Los comandos y el guion de ejemplo (`firmware/claude/CLK_projects/CLK_CH32V203K8T_v1c/depurar_1c.gdb`) son los mismos.
- Valen los mismos cuidados de Linux: `flushregs` después de `monitor reset halt`, `compare-sections .text` al terminar, y `make flash` si quedó un breakpoint escrito en la flash.

## 10. Simulación de la neurona LIF (guía NEU)

⚠️ Sin verificar en Windows. Con Python 3 instalado (el mismo de §8), desde la raíz del repo:

```bat
py firmware\claude\NEU_projects\sim_lif.py
```

Solo usa la biblioteca estándar de Python, así que no hay que instalar nada más.

## 11. Recopilatorio PDF de los relojes

⚠️ Sin verificar en Windows. Es el mismo script de [linux-omarchy.md §12](linux-omarchy.md#12-recopilatorio-pdf-de-los-relojes-pypdf--reportlab), pero tiene tres dependencias que en Windows hay que resolver aparte:

1. `py -m pip install pypdf reportlab cryptography`
2. `pdftotext`, de poppler para Windows (`‹por confirmar›` cómo instalarlo; no hay una fuente oficial citada), en el `PATH`.
3. Chrome o Edge, como en el §8 (variable `CHROME` si no está en el `PATH`).

`‹por confirmar›`: el script busca la fuente Liberation Sans en `/usr/share/fonts/liberation/`. En Windows habría que cambiar esa ruta en `registrar_fuentes()` (por ejemplo, a Arial en `C:\Windows\Fonts\`).

El glosario de siglas (`firmware/claude/NEU_projects/glosario/generar_glosario.py`) solo necesita pypdf, reportlab y Chrome o Edge (no usa `pdftotext`). Tiene el mismo `‹por confirmar›` de la ruta de la fuente, en `numerar()`. ⚠️ Sin probar.

## 12. Dos WCH-LinkE conectados a la vez

⚠️ Sin verificar en Windows. OpenOCD es el mismo de WCH, así que `adapter serial` debería funcionar igual que en [linux-omarchy.md §13](linux-omarchy.md#13-dos-wch-linke-conectados-a-la-vez):

```bash
make flash LINK=<serie>
```

`‹por confirmar›`: dónde ver el número de serie de cada Link en Windows (posiblemente en el Administrador de dispositivos, en las propiedades del dispositivo; no hay una fuente oficial citada). Cada Link aparece como un `COMx` distinto.
