# CLK_projects: respaldo de los proyectos de las perillas del reloj

Copias de los proyectos de `firmware/manual/` para estudiar el reloj del CH32V203K8T6. Las hizo Claude el 2026-10-04, a pedido del usuario, como respaldo ordenado. Los proyectos originales de `v1` no se pueden mover de lugar, porque MRS2 guarda rutas absolutas en su estado local.

La **guía de estudio** de todos estos pasos está en [`firmware/manual/CLK_CH32V203K8T_v1a/README.md`](../../manual/CLK_CH32V203K8T_v1a/README.md), y lo que se midió en cada paso, en la [bitácora](../../../docs/bitacora.md).

| Carpeta | Original en `firmware/manual/` | Nombre interno | Paso | Qué hace |
|---|---|---|---|---|
| `CLK_CH32V203K8T_v1a/` | `CLK_CH32V203K8T_v1a/` | `CLK_CH32V203K8T_v1a_claude` | 0 y 1a | Reloj del sistema desde el cristal (HSE ×12). Imprime `RCC_CTLR`, `RCC_CFGR0` y `EXTEN_CTR` campo por campo |
| `CLK_CH32V203K8T_v1b/` | `CLK_CH32V203K8T_v1b/` | `CLK_CH32V203K8T_v1b_claude` | 1b | Lo mismo, con el reloj del sistema desde el HSI |
| `CLK_CH32V203K8T_v1c/` | `CLK_CH32V203K8T_v1c/` | `CLK_CH32V203K8T_v1c_claude` | 1c | El 1b más una traza de `SetSysClockTo96_HSI()`, paso por paso. Trae además `depurar_1c.gdb`, el guion de GDB del 1c con el depurador (ver abajo) |
| `CLK_CH32V203K8T_v2/` | `CLK_projects/CLK_CH32V203K8T_v2/` | `CLK_CH32V203K8T_v2_claude` | 2 | El RTC contando el cristal como regla para medir el HSI |
| `CLK_CH32V203K8T_v3/` | `CLK_projects/CLK_CH32V203K8T_v3/` | `CLK_CH32V203K8T_v3_claude` | 3 | Ventanas de 500 ms hechas por TIM1 con interrupción; mide el HSI contra el RTC |
| `CLK_CH32V203K8T_v4/` | `CLK_projects/CLK_CH32V203K8T_v4/` | `CLK_CH32V203K8T_v4_claude` | 4 | Barrido de HSITRIM de 0 a 31 con la regla del paso 3; deja el trim más cercano a 8 MHz |
| `CLK_CH32V203K8T_v5/` | `CLK_projects/CLK_CH32V203K8T_v5/` | `CLK_CH32V203K8T_v5_claude` | 5 | Trim 18 como referencia y BRR desajustado de a 1 hasta ±9 % para encontrar el límite de la UART |
| `CLK_CH32V203K8T_v6/` | `CLK_projects/CLK_CH32V203K8T_v6/` | `CLK_CH32V203K8T_v6_claude` | 6 | HSE encendido y apagado con el LSI como regla, prueba de fase en los trims 17–19, y efecto de MCO = HSI |

## En qué se diferencian de los originales

- **Solo cambia el nombre interno:** tiene el sufijo `_claude` en `.project`, `.template`, `.launch` y en el nombre del `.wvproj`. Así, un original y su copia se pueden abrir juntos en MRS2 sin chocar (ver `CLAUDE.md`). El código (`User/`, `Core/`, `Debug/`, `Peripheral/`, `Startup/`, `Ld/`), el `.cproject` y el `Makefile` son copias byte a byte, con el CRLF de WCH intacto.
- **No se copiaron** `obj/` ni `.mrs/`, que son estado local, ni el `README.md` de la guía, para que no haya dos versiones que se desactualicen.
- **Son una foto del 2026-10-04.** No se actualizan solas cuando cambian los originales. El historial completo está en git.

## Compilar y flashear

Igual que cualquier proyecto del repo: `make` / `make flash` desde la carpeta (verificado: todos compilan sin avisos), o F7/F8 abriéndolo en MRS2.

## Depurar el 1c desde la terminal

`CLK_CH32V203K8T_v1c/depurar_1c.gdb` es el guion de GDB con que Claude hizo el paso 1c con el depurador el 2026-10-04. No está en el original de `firmware/manual/`, porque ese proyecto es del usuario. Sirve para los dos proyectos, porque el código es idéntico. Se corre desde la carpeta del proyecto, después de `make` y `make flash`, con OpenOCD andando en otra terminal (`openocd-mrs2-riscv`):

```bash
/opt/wch/mounriver-studio-toolchain-riscv-gcc/bin/riscv-none-embed-gdb -q -batch -x depurar_1c.gdb
```

Avanza con `next` por `SetSysClockTo96_HSI()`, imprime los registros del reloj después de cada línea, deja correr hasta `main()`, muestra la traza que guardó el programa y, al final, compara la flash con el `.elf` (`compare-sections`). Los resultados y el cuidado con las sesiones cortadas están en la guía (paso 1, *Opcional: con el depurador*) y en la bitácora.
