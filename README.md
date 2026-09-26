# Computador neuromórfico

Investigación paso a paso para construir un computador neuromórfico con microcontroladores **WCH CH32 (RISC-V)**, desarrollado con **MounRiver Studio II** y el programador **WCH-LinkE**.

Se documenta **en paralelo para 🐧 Omarchy/Arch Linux y 🪟 Windows**. El trabajo práctico se hace en Omarchy, y los pasos de Windows se marcan como ⚠️ sin verificar hasta probarlos.

Todo el proceso queda documentado en [docs/bitacora.md](docs/bitacora.md), desde la preparación del entorno.

## Estructura

```
computador_neuromorfico/
├── README.md
├── CLAUDE.md                  ← instrucciones para Claude Code (mantener bitácora)
├── docs/
│   ├── bitacora.md            ← registro cronológico de la investigación
│   ├── instalacion/
│   │   ├── README.md          ← tabla paso a paso Linux ↔ Windows
│   │   ├── linux-omarchy.md   ← guía Omarchy/Arch (verificada)
│   │   └── windows.md         ← guía Windows (⚠️ sin verificar)
│   ├── hardware.md            ← placa, programador, cableado, pinout
│   └── referencias.md         ← manuales, papers, links
└── firmware/
    └── Blink_CH32V203K8T/     ← prueba del entorno (blink LED1/LED2)
```

Cada etapa del firmware va en su propia carpeta dentro de `firmware/`.

## Compilar y flashear

El mismo `Makefile` funciona en los dos sistemas: detecta Windows y usa el toolchain de MounRiver Studio.

| | 🐧 Omarchy / Arch | 🪟 Windows (Git Bash) |
|---|---|---|
| Compilar | `make` | `make` |
| Flashear | `make flash` | `make flash` |
| Limpiar | `make clean` | `make clean` |
| Requisitos | [linux-omarchy.md](docs/instalacion/linux-omarchy.md) | [windows.md](docs/instalacion/windows.md) |

Los proyectos también se abren en MounRiver Studio (`mounriverstudio`), que usa sus archivos `.project` y `.cproject`.

## Hardware actual

| Elemento | Modelo |
|---|---|
| MCU | CH32V203K8T6 (RISC-V V4B, 64 KB flash, 20 KB SRAM) |
| Placa | CH32V203K-R0-1v0 (EVT oficial WCH) |
| Programador | WCH-LinkE R0-1v3, firmware 2.18, **modo RISC-V** (`1a86:8010`) |

Más detalles en [docs/hardware.md](docs/hardware.md).
