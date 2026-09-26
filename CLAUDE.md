# Instrucciones para Claude Code

- Idioma de la documentación y las respuestas: español.
- **Cada sesión de trabajo se documenta** en `docs/bitacora.md`: agrega una entrada nueva con la fecha, qué se hizo, los problemas que aparecieron y cómo se resolvieron. Si cambia la instalación, el hardware o el cableado, actualiza también `docs/instalacion.md` o `docs/hardware.md`.
- Los proyectos nuevos van en `workspace/<Nombre>_<MCU>/`. Para crearlos, parte de la plantilla del SDK de MRS2 (`/usr/share/MRS2/MRS-linux-x64/resources/app/resources/linux/components/WCH/SDK/default/RISC-V/<serie>/NoneOS/<chip>.zip`) y agrégale un `Makefile` como el de `workspace/Blink_CH32V203K8T/`.
- Haz commit al terminar cada paso con sentido propio, con mensajes en español.
- Para paquetes de AUR usa `yay`, nunca `pacman` directamente. `sudo` pide contraseña, así que los comandos que lo necesiten los ejecuta el usuario.
- El WCH-LinkE debe estar en modo RISC-V (`lsusb` → `1a86:8010`). Si aparece `1a86:8012` (modo ARM/DAP), el usuario debe mantener presionado ModeS mientras lo conecta.
