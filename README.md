# Computador neuromórfico

Investigación paso a paso para construir un computador neuromórfico con microcontroladores **WCH CH32 (RISC-V)**, desarrollado con **MounRiver Studio II** y el programador **WCH-LinkE**.

Se documenta **en paralelo para 🐧 Omarchy/Arch Linux y 🪟 Windows**. El trabajo práctico se hace en Omarchy, y los pasos de Windows se marcan como ⚠️ sin verificar hasta probarlos.

Todo el proceso queda documentado en [docs/bitacora.md](docs/bitacora.md), desde la preparación del entorno.

<table>
  <tr>
    <td><img src="docs/img/01-placa-ch32v203-blink.jpeg" alt="Placa CH32V203K8T6 EVT con el blink funcionando" width="100%"></td>
    <td><img src="docs/img/02-wch-linke-modo-riscv.jpeg" alt="WCH-LinkE en modo RISC-V" width="100%"></td>
    <td><img src="docs/img/03-placa-jumpers-led-p1.jpeg" alt="Jumpers LED1→PA0 y LED2→PA1 en el header P1" width="100%"></td>
  </tr>
  <tr>
    <td align="center"><sub>CH32V203K8T6 EVT con el blink funcionando (LED2 encendido)</sub></td>
    <td align="center"><sub>WCH-LinkE en modo RISC-V (LED azul apagado)</sub></td>
    <td align="center"><sub>Jumpers LED1→PA0 y LED2→PA1 en el header P1</sub></td>
  </tr>
</table>

Más fotos en [documentation_photos/](documentation_photos/).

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
│   ├── conceptos/             ← explicaciones de fondo (p. ej. relojes HSI vs HSE)
│   ├── bitacoras_de_sesiones_/ ← lo revisado y aprendido en cada sesión de estudio
│   ├── referencias.md         ← manuales, papers, links
│   └── img/                   ← imágenes usadas en este README
├── documentation_photos/      ← registro fotográfico del proceso
└── firmware/
    ├── manual/                ← proyectos que escribe el usuario desde cero, para aprender
    │   ├── Blink_CH32V203K8T/
    │   ├── EXTI_CH32V203K8T/
    │   └── CLK_CH32V203K8T6_v1/ ← perillas del reloj paso a paso, con guía de estudio en su README (en curso)
    └── claude/                ← proyectos armados por Claude Code
        ├── Blink_CH32V203K8T/ ← prueba del entorno (blink LED1/LED2)
        └── RelojHSI_CH32V203K8T/ ← mide el HSI contra el cristal (E1–E3, enganche HSI↔HSE)
```

Cada etapa del firmware va en su propia carpeta dentro de `firmware/manual/` o `firmware/claude/`, según quién la escribió.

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
