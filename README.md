# MounRiver / CH32 — Workspace

Proyectos con microcontroladores **WCH CH32 (RISC-V)** usando **MounRiver Studio II** y un programador **WCH-LinkE**, en Omarchy (Arch Linux).
Separado de los entornos de Arduino y ESP32.

## Estructura

```
~/Embedded/mounriver/
├── README.md                 ← este archivo
├── CLAUDE.md                 ← instrucciones para Claude Code (mantener bitácora)
├── docs/
│   ├── bitacora.md           ← registro cronológico de todo lo hecho
│   ├── instalacion.md        ← guía reproducible de instalación en Arch/Omarchy
│   ├── hardware.md           ← placa, programador, cableado, pinout
│   └── referencias.md        ← manuales, esquemáticos, links
└── workspace/
    └── Blink_CH32V203K8T/    ← proyecto de prueba (blink LED1/LED2)
```

## Uso rápido

```bash
cd workspace/Blink_CH32V203K8T
make          # compila → obj/CH32V203K8T6.hex
make flash    # borra, graba, verifica y resetea vía WCH-LinkE
make clean
```

El proyecto también se abre en MounRiver Studio (`mounriverstudio`), que usa los archivos `.project` y `.cproject`.

## Hardware actual

| Elemento | Modelo |
|---|---|
| MCU | CH32V203K8T6 (RISC-V V4B, 64 KB flash, 20 KB SRAM) |
| Placa | CH32V203K-R0-1v0 (EVT oficial WCH) |
| Programador | WCH-LinkE R0-1v3, firmware 2.18, **modo RISC-V** (`1a86:8010`) |

Más detalles en [docs/hardware.md](docs/hardware.md).
