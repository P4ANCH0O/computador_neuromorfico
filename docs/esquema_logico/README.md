# Esquema lógico del CH32V203K8T6

**[CH32V203K8T6_esquema_logico.pdf](CH32V203K8T6_esquema_logico.pdf)**: 12 páginas en A4 horizontal con el esquema lógico de lo que se estudió en el proyecto, dibujado con el **mecanismo de caja negra**. De cada bloque se dibujan solo las entradas, las salidas y los bits de registro que lo controlan, porque WCH no publica el circuito interno. Cada bloque y cada nombre lleva un número `[n]` que apunta a la tabla de referencias del final del PDF, con la página exacta de donde salió y si el dato es del fabricante, medido en la placa o una interpretación propia.

Solo cubre el **CH32V203K8T6** (familia `CH32V20x_D6`, LQFP32). Lo que el manual describe para otros chips de la familia está listado aparte, en la página de notas.

> **Generado con Claude.** El esquema, el generador (`fuente/generar_esquema.py`) y este README los hizo Claude Code (modelo Claude Opus 5.5, de Anthropic) el 2026-10-04, a pedido del usuario. Claude buscó y verificó los datos en las copias locales del datasheet y del manual de referencia, escribió el código que dibuja las láminas y revisó cada lámina renderizada. Como cualquier documento generado, conviene contrastarlo con las fuentes citadas: cada bloque lleva su referencia `[n]` para hacerlo fácil.

## Contenido

| Pág. | Lámina | Pregunta que responde |
|---|---|---|
| 1 | Portada, índice y convenciones | ¿Cómo se lee el documento? |
| 2 | 1 · El montaje completo | ¿Qué está conectado a qué (PC, WCH-LinkE, placa, pines)? |
| 3 | 2 · Arquitectura interna del K8T6 | ¿Cómo está organizado el chip (núcleo, buses, periféricos)? |
| 4 | 3 · Árbol de relojes 1/2 | ¿De dónde sale cada reloj y qué bit lo controla? |
| 5 | 4 · Árbol de relojes 2/2 | ¿Cómo llega el reloj a cada periférico? |
| 6 | 5 · Registros de control, bit a bit | ¿Dónde está cada control dentro de los registros? |
| 7 | 6 · Secuencia de arranque (formas de onda) | ¿En qué orden se encienden las cosas? |
| 8 | 7 · Dominio de respaldo y RTC | ¿Por qué el RTC necesita tantos pasos? |
| 9 | 8 · El montaje de medición del paso 2 | ¿Cómo se mide el HSI con el cristal como regla? |
| 10–11 | Referencias | ¿De dónde salió cada bloque y cada nombre? |
| 12 | Notas | Qué quedó fuera, qué falta confirmar y cómo regenerar |

Las láminas también están sueltas como SVG en [`laminas/`](laminas/); GitHub las muestra directamente.

## Cómo regenerarlo

Las láminas se dibujan por código con **schemdraw** ([github.com/cdelker/schemdraw](https://github.com/cdelker/schemdraw), licencia MIT). El PDF se arma imprimiendo un HTML con Chromium sin ventana. Para corregir o agregar algo, se edita [`fuente/generar_esquema.py`](fuente/generar_esquema.py) y se vuelve a correr. Los datos están en el mismo archivo: la lista `REFS` (referencias), una función por lámina, y las listas `NO_APLICA` y `POR_CONFIRMAR`.

| | 🐧 Linux | Estado | 🪟 Windows | Estado |
|---|---|---|---|---|
| Instalar schemdraw | `python3 -m venv ~/.venvs/esquema` y `~/.venvs/esquema/bin/pip install schemdraw` (o `sudo pacman -S python-schemdraw`, repo `extra`) | ✅ (venv, schemdraw 0.23) | `py -m pip install schemdraw` | ⚠️ |
| Navegador para el PDF | Chromium (ya instalado en el sistema) | ✅ | Chrome o Edge; si no los encuentra, definir la variable `CHROME` con la ruta del ejecutable | ⚠️ |
| Generar | `~/.venvs/esquema/bin/python docs/esquema_logico/fuente/generar_esquema.py` | ✅ | `py docs\esquema_logico\fuente\generar_esquema.py` | ⚠️ |

El script escribe las láminas en `laminas/`, un HTML intermedio en `fuente/esquema_logico.html` (ignorado por git) y el PDF en esta carpeta.

## Cómo se hizo

- **Datos:** salen de las páginas citadas de las copias locales del manual de referencia (L10) y del datasheet (L11), de los archivos del SDK (L1) y de las mediciones de la bitácora (2026-10-02 a 2026-10-04). La base del árbol de relojes es la Fig. 2-3 del datasheet, propia del CH32V203, y no la Fig. 3-3 del manual, que mezcla varios chips.
- **Dibujo:** cajas, multiplexores y compuertas armados con las primitivas de dibujo de schemdraw; las formas de onda con `logic.TimingDiagram` (formato WaveJSON de WaveDrom).
- **Dos detalles técnicos resueltos:**
  - schemdraw no traslada el `clip-path` de las formas de onda cuando se mueven con `.at()`, y quedaban invisibles. El script lo quita al guardar.
  - DejaVu Sans no está instalada en este sistema y Chromium caía a una letra con serifa; se usa `Liberation Sans, Arial, Helvetica, sans-serif`.
