# Computador neuromórfico

Investigación paso a paso para construir un computador neuromórfico con microcontroladores **WCH CH32 (RISC-V)**, desarrollado con **MounRiver Studio II** y el programador **WCH-LinkE** en Omarchy (Arch Linux).

Todo el proceso queda documentado en [docs/bitacora.md](docs/bitacora.md), desde la preparación del entorno.

## Estructura

```
computador_neuromorfico/
├── README.md
├── CLAUDE.md                  ← instrucciones para Claude Code (mantener bitácora)
├── docs/
│   ├── bitacora.md            ← registro cronológico de la investigación
│   ├── instalacion.md         ← entorno: MRS2, toolchain, udev, WCH-LinkE
│   ├── hardware.md            ← placa, programador, cableado, pinout
│   └── referencias.md         ← manuales, papers, links
└── firmware/
    └── Blink_CH32V203K8T/     ← prueba del entorno (blink LED1/LED2)
```

Cada etapa del firmware va en su propia carpeta dentro de `firmware/`.

## Compilar y flashear

```bash
cd firmware/Blink_CH32V203K8T
make          # compila → obj/CH32V203K8T6.hex
make flash    # borra, graba, verifica y resetea vía WCH-LinkE
make clean
```

Los proyectos también se abren en MounRiver Studio (`mounriverstudio`), que usa sus archivos `.project` y `.cproject`.

## Hardware actual

| Elemento | Modelo |
|---|---|
| MCU | CH32V203K8T6 (RISC-V V4B, 64 KB flash, 20 KB SRAM) |
| Placa | CH32V203K-R0-1v0 (EVT oficial WCH) |
| Programador | WCH-LinkE R0-1v3, firmware 2.18, **modo RISC-V** (`1a86:8010`) |

Más detalles en [docs/hardware.md](docs/hardware.md).
