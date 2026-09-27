# Instrucciones para Claude Code

Proyecto de investigación: **computador neuromórfico** con MCUs WCH CH32 (RISC-V). Se avanza paso a paso.

- Idioma de la documentación y las respuestas: español.
- **Todo se documenta en paralelo para 🐧 Omarchy/Arch y 🪟 Windows.** El trabajo práctico se hace en Omarchy. Por cada paso nuevo:
  - agrega una fila en `docs/instalacion/README.md` (o la sección que corresponda) con la versión Linux y la de Windows;
  - detalla cada versión en `linux-omarchy.md` y `windows.md`;
  - marca el estado de cada una (✅ verificado · ⚠️ sin verificar · ❌ falló). Lo que no se pudo probar en Windows queda ⚠️ y cita la fuente oficial, sin inventar pasos. Usa `‹por confirmar›` para los datos desconocidos;
  - mantén el firmware y el `Makefile` multiplataforma.
- **Cada sesión de trabajo se documenta** en `docs/bitacora.md`: agrega una entrada nueva al final con la fecha, el objetivo, qué se hizo, los problemas que aparecieron y cómo se resolvieron, las decisiones tomadas y los pendientes. Si cambia el entorno, el hardware o el cableado, actualiza también `docs/instalacion/` o `docs/hardware.md`. **Toda fuente usada** (manual, datasheet, paper, web, foro, archivo local) se agrega a `docs/referencias.md` con el siguiente ID libre (`R#` web, `L#` local), la página o sección exacta (en PDFs, `#page=N`), para qué se usó, la fecha y su estado (✅ leída / 🔎 por revisar). Solo se marca ✅ si realmente se leyó, no si solo apareció en un resultado de búsqueda. En la bitácora se cita como `[R1, pág. 6]`.
- El firmware va en `firmware/<autor>/<Etapa>_<MCU>/`, con `<autor>` = `manual` (proyectos que el usuario escribe desde cero, para aprender) o `claude` (proyectos que arma Claude Code). Para crear un proyecto nuevo, parte de la plantilla del SDK de MRS2 (`/usr/share/MRS2/MRS-linux-x64/resources/app/resources/linux/components/WCH/SDK/default/RISC-V/<serie>/NoneOS/<chip>.zip`) y agrégale un `Makefile` como el de `firmware/claude/Blink_CH32V203K8T/`. Los archivos de WCH usan CRLF: mantenlos así.
- **Los proyectos `manual/` los escribe el usuario.** Claude no edita ni genera el código (`.c`/`.h`) de `firmware/manual/`, salvo que el usuario lo pida explícitamente; ahí el rol de Claude es explicar, revisar y razonar en conjunto, no escribir por él. Sí puede ayudar con la mecánica de repo (copiar el proyecto desde `~/mounriver-studio-projects/` sin corromper CRLF, armar el `Makefile`, actualizar la documentación).
- Al copiar un proyecto desde `~/mounriver-studio-projects/<Proyecto>/` al repo: copia solo `.cproject`, `.project`, `.template`, `.launch`, `Core/`, `Debug/`, `Ld/`, `Peripheral/`, `Startup/`, `User/`. Nunca copies `obj/`, `.mrs/`, ni `*.wvproj` (estado de build/IDE local, ya cubierto por `.gitignore` o simplemente no se agrega). No uses editores o herramientas que reescriban saltos de línea (evita `dos2unix`, pegar en un editor que normalice EOL); con `core.autocrlf` en `false` (el default de este repo), un `cp` normal preserva el CRLF de WCH.
- Haz commit al terminar cada paso con sentido propio, con mensajes en español, y luego `git push`.
- Este repo es solo para este proyecto. Los proyectos que no tienen relación van en `~/Embedded/mounriver/workspace/`, fuera de este repo.
- Para paquetes de AUR usa `yay`, nunca `pacman` directamente. `sudo` pide contraseña, así que los comandos que lo necesiten los ejecuta el usuario.
- El WCH-LinkE debe estar en modo RISC-V (`lsusb` → `1a86:8010`). Si aparece `1a86:8012` (modo ARM/DAP), el usuario debe mantener presionado ModeS mientras lo conecta.
