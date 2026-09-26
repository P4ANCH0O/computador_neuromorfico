# Instrucciones para Claude Code

Proyecto de investigación: **computador neuromórfico** con MCUs WCH CH32 (RISC-V). Se avanza paso a paso.

- Idioma de la documentación y las respuestas: español.
- **Cada sesión de trabajo se documenta** en `docs/bitacora.md`: agrega una entrada nueva al final con la fecha, el objetivo, qué se hizo, los problemas que aparecieron y cómo se resolvieron, las decisiones tomadas y los pendientes. Si cambia el entorno, el hardware o el cableado, actualiza también `docs/instalacion.md` o `docs/hardware.md`. **Toda fuente usada** (manual, datasheet, paper, web, foro, archivo local) se agrega a `docs/referencias.md` con el siguiente ID libre (`R#` web, `L#` local), la página o sección exacta (en PDFs, `#page=N`), para qué se usó, la fecha y su estado (✅ leída / 🔎 por revisar). Solo se marca ✅ si realmente se leyó, no si solo apareció en un resultado de búsqueda. En la bitácora se cita como `[R1, pág. 6]`.
- El firmware va en `firmware/<Etapa>_<MCU>/`. Para crear un proyecto nuevo, parte de la plantilla del SDK de MRS2 (`/usr/share/MRS2/MRS-linux-x64/resources/app/resources/linux/components/WCH/SDK/default/RISC-V/<serie>/NoneOS/<chip>.zip`) y agrégale un `Makefile` como el de `firmware/Blink_CH32V203K8T/`. Los archivos de WCH usan CRLF: mantenlos así.
- Haz commit al terminar cada paso con sentido propio, con mensajes en español, y luego `git push`.
- Este repo es solo para este proyecto. Los proyectos que no tienen relación van en `~/Embedded/mounriver/workspace/`, fuera de este repo.
- Para paquetes de AUR usa `yay`, nunca `pacman` directamente. `sudo` pide contraseña, así que los comandos que lo necesiten los ejecuta el usuario.
- El WCH-LinkE debe estar en modo RISC-V (`lsusb` → `1a86:8010`). Si aparece `1a86:8012` (modo ARM/DAP), el usuario debe mantener presionado ModeS mientras lo conecta.
