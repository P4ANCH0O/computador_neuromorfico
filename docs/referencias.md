# Referencias

## Documentación oficial WCH
- [CH32V20x Evaluation Board Reference (EN)](https://static.chipdip.ru/lib/165/DOC045165119.pdf): la **pág. 6** describe la placa CH32V203K-R0. Hay una copia local en `docs/CH32V20x-Evaluation-Board-Reference-EN.pdf`, que no está en git.
- [Página del producto CH32V203](https://www.wch-ic.com/products/CH32V203.html): datasheet, reference manual, EVT (ejemplos y esquemáticos)
- [openwch/ch32v20x (GitHub)](https://github.com/openwch/ch32v20x): ejemplos EVT oficiales
- MounRiver Studio: <http://www.mounriver.com/>

## Comunidad
- [Zephyr: WCH CH32V203EVT](https://docs.zephyrproject.org/latest/boards/wch/ch32v203c8t6evt/doc/index.html): confirma que los LEDs no vienen conectados y hay que puentearlos
- [Notas CH32V203C8T6-EVT-R0 (gist)](https://gist.github.com/eeucalyptus/9fbb01195abe126a14aaaf1619096db1)

## AUR
- [mounriverstudio-bin](https://aur.archlinux.org/packages/mounriverstudio-bin)
- [mounriver-studio-toolchain-bin](https://aur.archlinux.org/pkgbase/mounriver-studio-toolchain-bin)

## Rutas útiles del sistema
| Qué | Ruta |
|---|---|
| IDE | `/usr/share/MRS2/MRS-linux-x64/` |
| SDK / plantillas | `/usr/share/MRS2/MRS-linux-x64/resources/app/resources/linux/components/WCH/SDK/default/RISC-V/` |
| OpenOCD WCH | `…/components/WCH/OpenOCD/OpenOCD/bin/` (wrapper: `openocd-mrs2-riscv`) |
| GCC8 (AUR) | `/opt/wch/mounriver-studio-toolchain-riscv-gcc/bin/riscv-none-embed-gcc` |
| GCC8/12/15 del IDE | `…/components/WCH/Toolchain/` |
