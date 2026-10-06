# NEU_projects: versiones de referencia y herramientas de Claude para el estudio de las neuronas

Carpeta de Claude para el tema NEU (neuronas y *spikes* con dos CH32V203K8T6). La **guía de estudio** está en [`firmware/manual/NEU_projects/GUIA.md`](../../manual/NEU_projects/GUIA.md), y las preguntas, en [`firmware/manual/NEU_projects/README.md`](../../manual/NEU_projects/README.md).

## Qué hay

| Archivo | Qué es |
|---|---|
| `NEU_CH32V203K8T_v1/` | **Etapa 1, versión de referencia de Claude** (nombre interno `NEU_CH32V203K8T_v1_claude`). Emite un *spike* por PA5 cada segundo y lo recibe por PA6 con EXTI6 (`EXTI9_5_IRQHandler`); cuenta emitidos y recibidos, cambia el LED1 (PA0) con cada *spike* recibido, e imprime campo por campo los registros de GPIO, AFIO y EXTI que quedaron configurados. Las perillas de 1b y 1c son `#define` en `User/main.c`, l. 40–43. Montaje: un jumper de PA5 a PA6. Compila sin avisos (🐧 ✅, 2026-10-06); en la placa, ⚠️ sin probar |
| `sim_lif.py` | Simulación en Python de la neurona LIF de la guía, con la misma aritmética entera que se propone para el chip. De aquí salen los valores de *Qué deberías ver* de las etapas 3, 5 y 6 |
| `glosario/` | `generar_glosario.py` (los datos de cada sigla) y `plantilla.html`: arman [`firmware/manual/NEU_projects/Glosario_siglas_CH32V203K8T6.pdf`](../../manual/NEU_projects/Glosario_siglas_CH32V203K8T6.pdf). Para agregar una sigla, se suma una fila a `SIGLAS` y se vuelve a correr |
| `recopilatorio/` | `generar_recopilatorio.py` y `paginas_propias.html`: arman [`firmware/manual/NEU_projects/Recopilatorio_relojes_CH32V203K8T6.pdf`](../../manual/NEU_projects/Recopilatorio_relojes_CH32V203K8T6.pdf), las 30 páginas para imprimir sobre los relojes. Cómo correrlo: `docs/instalacion/linux-omarchy.md` §12 |

## Cómo se trabaja en NEU

- **Claude escribe primero su versión de cada etapa** (pedido del usuario, 2026-10-06), como referencia. Después, el usuario escribe la suya en `firmware/manual/NEU_projects/`, con el mismo nombre de carpeta, y la compara con esta al terminar.
- **Cada versión de Claude es un proyecto MRS2 completo.** Se armó a partir de un proyecto creado con el asistente (`claude/CLK_projects/CLK_CH32V203K8T_v3`, idéntico a la plantilla del SDK en `Core/`, `Debug/`, `Ld/`, `Peripheral/`, `Startup/` y `User/`, salvo el reloj desde el HSI). Lleva el nombre interno con el sufijo `_claude` en `.project`, `.template`, `.launch` y `.wvproj`, para que se pueda abrir en MRS2 junto con la del usuario sin chocar. Los archivos de WCH conservan el CRLF, y los comentarios van sin tildes, porque MRS2 los abre como GBK.
- **Compilar y flashear:** `make` / `make flash` desde la carpeta de la versión, y después `make clean`; o F7/F8 abriéndola en MRS2. Con las dos placas conectadas: `make flash LINK=<serie del WCH-LinkE>`. El `Makefile` de las versiones NEU agrega esa variable al de los proyectos anteriores (`docs/instalacion/linux-omarchy.md` §13).
- **El respaldo de las versiones cerradas del usuario** (la regla de `CLAUDE.md`) chocaría con estas carpetas, porque tienen el mismo nombre. Dónde va: ‹por confirmar con el usuario›.

## Correr la simulación

```bash
python3 firmware/claude/NEU_projects/sim_lif.py
```

Solo usa la biblioteca estándar de Python 3. Se verificó el 2026-10-04 en Omarchy (🐧 ✅). En Windows debería funcionar igual con `py firmware\claude\NEU_projects\sim_lif.py` (🪟 ⚠️ sin probar).

Para predecir con otros parámetros, cambia los argumentos de las funciones en el bloque `if __name__ == '__main__'`:
- `isi_corriente()`: etapa 3a, corriente constante;
- `entradas_por_salida()`: etapas 3b y 5, una entrada cada M tics;
- `fase_acopladas()`: etapa 6, dos neuronas acopladas con relojes distintos.

Es una simulación ideal: el *spike* llega al instante, y no modela el retardo de la interrupción. Los valores de la placa pueden diferir.
