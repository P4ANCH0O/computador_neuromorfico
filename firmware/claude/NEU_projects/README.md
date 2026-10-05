# NEU_projects: respaldo y herramientas de Claude para el estudio de las neuronas

Carpeta de Claude para el tema NEU (neuronas y *spikes* con dos CH32V203K8T6). La **guía de estudio** está en [`firmware/manual/NEU_projects/GUIA.md`](../../manual/NEU_projects/GUIA.md), y las preguntas, en [`firmware/manual/NEU_projects/README.md`](../../manual/NEU_projects/README.md).

## Qué hay

| Archivo | Qué es |
|---|---|
| `sim_lif.py` | Simulación en Python de la neurona LIF de la guía, con la misma aritmética entera que se propone para el chip. De aquí salen los valores de *Qué deberías ver* de las etapas 3, 5 y 6 |
| `glosario/` | `generar_glosario.py` (los datos de cada sigla) y `plantilla.html`: arman [`firmware/manual/NEU_projects/Glosario_siglas_CH32V203K8T6.pdf`](../../manual/NEU_projects/Glosario_siglas_CH32V203K8T6.pdf). Para agregar una sigla, se suma una fila a `SIGLAS` y se vuelve a correr |
| `recopilatorio/` | `generar_recopilatorio.py` y `paginas_propias.html`: arman [`firmware/manual/NEU_projects/Recopilatorio_relojes_CH32V203K8T6.pdf`](../../manual/NEU_projects/Recopilatorio_relojes_CH32V203K8T6.pdf), las 30 páginas para imprimir sobre los relojes. Cómo correrlo: `docs/instalacion/linux-omarchy.md` §12 |

Cuando se cierre cada versión de `firmware/manual/NEU_projects/`, su respaldo se copiará aquí con el sufijo `_claude`, igual que en `CLK_projects` (ver `CLAUDE.md`).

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
