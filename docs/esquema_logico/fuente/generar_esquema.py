#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Esquema logico del CH32V203K8T6: genera las laminas (SVG) y el PDF.

Dibuja con schemdraw (https://github.com/cdelker/schemdraw, licencia MIT) y
arma el PDF imprimiendo un HTML con Chromium (o Google Chrome) sin ventana.

Uso, desde la raiz del repo:
    python3 docs/esquema_logico/fuente/generar_esquema.py

Requisitos e instalacion (Linux y Windows): ver docs/esquema_logico/README.md.

Cada bloque y cada nombre de las laminas lleva una etiqueta [n] que apunta a
la lista REFS de este archivo; esa lista se imprime en el PDF como tabla de
referencias.
"""

import html
import os
import shutil
import subprocess
import sys

import schemdraw
import schemdraw.elements as elm
import schemdraw.logic as logic
from schemdraw.segments import Segment, SegmentCircle, SegmentPoly, SegmentText

schemdraw.use('svg')

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(AQUI)
LAMINAS = os.path.join(BASE, 'laminas')
PDF = os.path.join(BASE, 'CH32V203K8T6_esquema_logico.pdf')
HTML = os.path.join(AQUI, 'esquema_logico.html')

FECHA = '2026-10-04'
VERSION = '1.0'

# Lista con respaldos: Liberation Sans (Linux), Arial (Windows), sans-serif.
FUENTE = 'Liberation Sans, Arial, Helvetica, sans-serif'

# Colores (convencion de la portada)
NEGRO = '#1d1d1f'
AZUL = '#1f5fbf'       # senal de reloj
NARANJA = '#c25e00'    # control: bit que escribe el software
VERDE = '#2e7d32'      # estado: bit que escribe el hardware
MORADO = '#6a1b9a'     # datos (UART, SWD)
ROJO = '#b71c1c'       # alimentacion
GRIS = '#9e9e9e'       # no existe en el K8T6 o no se usa
GRIS_TXT = '#6b6b6b'
REF = '#7a7a7a'        # etiquetas [n]
FONDO_USO = '#e7effb'  # bloque usado en el proyecto
FONDO_VAL = '#fff4d6'  # valor configurado o medido
BORDE_VAL = '#d19a00'


# ---------------------------------------------------------------------------
# Referencias: cada bloque o nombre de las laminas apunta a una de estas.
# estado: F = fabricante (manual, datasheet, codigo de WCH)
#         M = medido en la placa del proyecto
#         I = interpretacion propia
# ---------------------------------------------------------------------------
R14 = 'RM CH32FV2x_V3x V2.5 [R14, copia local L10]'
R15 = 'Datasheet CH32V203DS0 V2.8 [R15, copia local L11]'
REFS = [
    ('rm_arbol', R14, 'Fig. 3-3, árbol de relojes de CH32F203/V203/V303', 'pág. 33', 'F'),
    ('ds_arbol', R15, 'Fig. 2-3, árbol de relojes del CH32V203 (sin I2S ni TRNG)', 'pág. 12', 'F'),
    ('ds_bloques', R15, 'Fig. 2-1, diagrama de bloques del sistema: núcleo, buses HB, PB1, PB2 y periféricos', 'pág. 9', 'F'),
    ('ds_recursos', R15, 'Tabla 2-1, recursos por modelo, columna K8: 64 KB flash, 20 KB SRAM, 26 GPIO, TIM1 + 3 generales, 2 USART, 1 SPI, 1 I2C, CAN, USBD, sin USBHD', 'pág. 6', 'F'),
    ('ds_pinout', R15, '3.1, pinout del CH32V203K8T6 (LQFP32): sin VBAT, sin PC13–PC15 ni OSC32', 'pág. 21', 'F'),
    ('ds_pines', R15, 'Tabla 3-1-1, definición de pines: OSC_IN/PD0 y OSC_OUT/PD1 (pág. 23); PA8 = MCO/TIM1_CH1/USART1_CK, PA9 = USART1_TX, PA13 = SWDIO, PA14 = SWCLK (pág. 25)', 'pág. 23 y 25', 'F'),
    ('rm_ctlr', R14, '3.4.1 RCC_CTLR: HSION[0], HSIRDY[1], HSITRIM[7:3], HSICAL[15:8] (solo lectura), HSEON[16], HSERDY[17], HSEBYP[18], CSSON[19], PLLON[24], PLLRDY[25] ("1: PLL locked")', 'pág. 41–42', 'F'),
    ('rm_cfgr0', R14, '3.4.2 RCC_CFGR0: SW[1:0], SWS[3:2], HPRE[7:4], PPRE1[10:8], PPRE2[13:11], ADCPRE[15:14], PLLSRC[16], PLLXTPRE[17], PLLMUL[21:18] (tabla del D6: 0000 = ×2 … 1110 = ×16, 1111 = ×18), USBPRE[23:22], MCO[27:24] (0100 SYSCLK, 0101 HSI, 0110 HSE, 0111 PLL/2)', 'pág. 43–45', 'F'),
    ('rm_exten', R14, '33.2.1 EXTEN_CTR, bit 4 HSIPRE: 0 = HSI÷2 al PLL, 1 = HSI sin dividir', 'pág. 618–619', 'F'),
    ('rm_bdctlr', R14, '3.4.9 RCC_BDCTLR: BDRST[16], RTCEN[15], RTCSEL[9:8] (11 = HSE dividido: ÷512 o ÷128 según el lote del D6); la fuente del RTC no se puede cambiar hasta un BDRST', 'pág. 55–56', 'F'),
    ('rm_rstsckr', R14, '3.4.10 RCC_RSTSCKR: LSION[0], LSIRDY[1]', 'pág. 56', 'F'),
    ('rm_apb2', R14, '3.4.7 RCC_APB2PCENR: AFIOEN[0], IOPAEN[2], IOPBEN[3], IOPDEN[5], ADC1EN[9], ADC2EN[10], TIM1EN[11], SPI1EN[12], USART1EN[14]', 'pág. 53', 'F'),
    ('rm_apb1', R14, '3.4.8 RCC_APB1PCENR: TIM2EN[0], TIM3EN[1], TIM4EN[2], WWDGEN[11], USART2EN[17], I2C1EN[21], USBDEN[23], CAN1EN[25], BKPEN[27], PWREN[28]', 'pág. 54', 'F'),
    ('rm_pwr', R14, 'Cap. 2 (PWR): Fig. 2-1, dominios de alimentación VDD, VDDA (incluye el PLL) y respaldo (pág. 22); PWR_CTLR.DBP (pág. 27); reset del dominio de respaldo (pág. 31)', 'pág. 22, 27 y 31', 'F'),
    ('rm_rtc', R14, 'Cap. 6 (RTC): Fig. 6-1, estructura: interfaz PB1, prescaler RTC_PRL/RTC_DIV, contador RTC_CNT de 32 bits, alarma (pág. 71); RTC_CTLRL: RSF, RTOFF, CNF (pág. 73); RTC_PSCR y RTC_CNT (pág. 74–75)', 'pág. 71–75', 'F'),
    ('rm_systick', R14, '9.5.5.1 STK_CTLR (0xE000F000): STE[0], STIE[1], STCLK[2] (0 = HCLK/8, 1 = HCLK), STRE[3], MODE[4], INIT[5]', 'pág. 124', 'F'),
    ('rm_osc', R14, '3.3: HSE y modo bypass (pág. 36); PLLSRC, PLLXTPRE y PLLMUL solo se escriben con el PLL apagado (pág. 37 y 44); el chip arranca en HSI y cambia de fuente solo si la destino está lista (pág. 38); CSS (pág. 39–40); MCO por PA8 en modo alternativo (pág. 39)', 'pág. 36–40', 'F'),
    ('ds_elec', R15, 'Tablas eléctricas: HSE 3–25 MHz, arranque 2,5 ms (pág. 46); HSI 8 MHz −1,0/+1,6 % de 0 a 70 °C y LSI 25–60 kHz (pág. 47); bloqueo del PLL ≤ 200 µs y tiempos de despertar (pág. 48)', 'pág. 46–48', 'F'),
    ('rm_usart', R14, '18.3: generador de baudios y tolerancia del receptor ≥ 3 % (pág. 294–295); USARTx_BRR (pág. 303)', 'pág. 294–303', 'F'),
    ('sdk', 'Plantilla del SDK de MRS2 [L1]', 'system_ch32v20x.c: SystemInit (l. 111), SystemCoreClockUpdate (l. 130), SetSysClock (l. 206), SetSysClockTo96_HSE (l. 531), SetSysClockTo96_HSI (l. 874). ch32v20x.h: HSE_VALUE (l. 36), HSI_VALUE (l. 44), RTC_BASE (l. 829), RCC_BASE (l. 863), EXTEN_BASE (l. 866), máscaras RCC (l. 3886–3988, 4101–4111). debug.c: Delay_Init y Delay_Ms (SysTick con STCLK = 0), USART_Printf_Init (USART1 en PA9). startup_ch32v20x_D6.S: copia .data y limpia .bss (l. 215–233), jal SystemInit (l. 249). ch32v20x_rcc.c: RCC_HSEConfig', 'archivos y líneas indicados', 'F'),
    ('evt', 'EVT de WCH RCC/HSI_Calibration [L13]', 'Detección de la división ÷128 o ÷512 del HSE hacia el RTC con el registro 0x40022030 (bits 27:24)', 'User/main.c', 'F'),
    ('link', 'WCH-Link User Manual V2.4 [R12]', 'Cambio de modo RISC-V/ARM (pág. 2); puerto serie USB-CDC (pág. 3); SWDIO = PA13 y SWCLK = PA14 en los CH32V20x (pág. 6)', 'pág. 2, 3 y 6', 'F'),
    ('hw', 'docs/hardware.md', 'Placa CH32V203K-R0-1v0: cristal Y1, botón RST S1, headers P1/P2, LED1/LED2 sin conectar (jumpers LED1→PA0 y LED2→PA1), cableado del WCH-LinkE (SWDIO, SWCLK, RX←PA9, 3V3, GND)', 'verificado en la placa el 2026-09-26', 'M'),
    ('med_reg', 'Bitácora 2026-10-03 y 2026-10-04', 'Registros leídos en la placa: 1a (HSE) RCC_CTLR = 0x03036E83, RCC_CFGR0 = 0x0029040A; 1b (HSI) 0x03006E83 y 0x0028040A, HSIPRE = 1; traza 1c (reset 0x00006E83 / 0x00000000, PLLRDY tardó 184 vueltas, SWS = SW al instante)', 'proyectos CLK_CH32V203K8T_v1a, v1b y v1c', 'M'),
    ('med_rtc', 'Bitácora 2026-10-04', 'Paso 2: RCC_BDCTLR = 0x00008300 (RTCSEL = 3, RTCEN = 1); 15 698–15 704 tics del RTC por Delay_Ms(1000), f_HSI ≈ 7 961 560 Hz (−0,48 %); control con el sistema en HSE: 15 625 tics exactos', 'proyecto CLK_projects/CLK_CH32V203K8T_v2', 'M'),
    ('med_hsi', 'Bitácora 2026-10-02', 'claude/RelojHSI: HSICAL = 110; este chip divide el HSE por 512 hacia el RTC; HSITRIM de −4,05 % a +2,81 %; con el HSE encendido el HSI se acelera +300…950 ppm y en el trim 18 se engancha en fase; el receptor del WCH-LinkE tolera −4,77…+6,15 %; BRR = 833', 'proyecto claude/RelojHSI_CH32V203K8T', 'M'),
    ('i_y1', 'docs/conceptos/relojes-hsi-hse.md', 'El cristal Y1 es de 8 MHz: lo asume HSE_VALUE y lo confirman SystemClk = 96 MHz con la UART legible y el control 2c; la marca impresa en Y1 no se leyó', 'paso 1', 'I'),
    ('i_vbat', 'Interpretación', 'El LQFP32 no tiene pin VBAT; según la Fig. 2-1 del RM, sin batería el dominio de respaldo queda en VDD. Se asume que en el K8T6 está unido a VDD por dentro (no documentado)', '—', 'I'),
    ('i_caja', 'Interpretación', 'Mecanismo de caja negra: de cada bloque se dibujan solo las entradas, salidas y bits de control que documenta WCH; el circuito interno no se publica', '—', 'I'),
]
NUM = {clave: i + 1 for i, (clave, *_rest) in enumerate(REFS)}


def r(*claves):
    """Texto de etiqueta de referencia: [3] o [3,7]."""
    return '[' + ','.join(str(NUM[c]) for c in claves) + ']'


def ancho_texto(txt, tam):
    """Ancho aproximado de un texto en unidades de dibujo (1 unidad = 36 pt).

    Estimacion conservadora: ~0,6 em por caracter (Liberation Sans/Arial es algo mas angosta).
    """
    linea = max(txt.split('\n'), key=len)
    return len(linea) * tam * 0.6 / 36


def ajustar(txt, ancho):
    """Tamano de letra maximo para que txt quepa en 'ancho' unidades."""
    linea = max(txt.split('\n'), key=len)
    return ancho * 36 / (0.6 * max(len(linea), 1))


# ---------------------------------------------------------------------------
# Primitivas de dibujo sobre schemdraw
# ---------------------------------------------------------------------------
class Hoja:
    """Una lamina: acumula segmentos de schemdraw y elementos extra."""

    def __init__(self, nombre):
        self.nombre = nombre
        self.segs = []
        self.extras = []

    # -- basicos ----------------------------------------------------------
    def linea(self, pts, color=NEGRO, lw=1.3, ls='-', flecha=None, z=None, punta=0.27):
        self.segs.append(Segment(pts, color=color, lw=lw, ls=ls, arrow=flecha,
                                 arrowwidth=punta * 0.63, arrowlength=punta, zorder=z))

    def rect(self, x0, y0, x1, y1, color=NEGRO, fill='white', lw=1.3, ls='-',
             radio=0.0, z=None):
        self.segs.append(SegmentPoly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)],
                                     color=color, fill=fill, lw=lw, ls=ls,
                                     cornerradius=radio, zorder=z))

    def poly(self, pts, color=NEGRO, fill='white', lw=1.3, ls='-', z=None):
        self.segs.append(SegmentPoly(pts, color=color, fill=fill, lw=lw, ls=ls, zorder=z))

    def texto(self, x, y, t, tam=10, color=NEGRO, ha='center', va='center',
              rot=0, bg=None, z=None):
        self.segs.append(SegmentText((x, y), t, align=(ha, va), rotation=rot,
                                     color=color, fontsize=tam, font=FUENTE,
                                     bgcolor=bg, zorder=z))

    def punto(self, x, y, color=AZUL):
        self.segs.append(SegmentCircle((x, y), 0.075, color=color, fill=color, zorder=5))

    def ref(self, x, y, *claves, ha='left', va='center', tam=8.5):
        self.texto(x, y, r(*claves), tam=tam, color=REF, ha=ha, va=va)

    # -- simbolos ---------------------------------------------------------
    def caja(self, x0, y0, x1, y1, titulo, sub=None, refs=(), usado=False,
             ausente=False, tam=11.5, color=NEGRO, ref_pos='arriba'):
        """Caja negra: solo se dibuja el borde y el nombre."""
        if ausente:
            self.rect(x0, y0, x1, y1, color=GRIS, fill='#f4f4f4', ls='--')
            color = GRIS
        else:
            self.rect(x0, y0, x1, y1, color=color, fill=FONDO_USO if usado else 'white')
        cx = (x0 + x1) / 2
        # si el texto no cabe, se achica la letra
        tam = min(tam, ajustar(titulo, x1 - x0 - 0.2))
        if sub:
            tam_sub = min(tam - 2.2, ajustar(sub, x1 - x0 - 0.2))
            self.texto(cx, (y0 + y1) / 2 + 0.22, titulo, tam=tam, color=color)
            self.texto(cx, (y0 + y1) / 2 - 0.25, sub, tam=tam_sub,
                       color=GRIS if ausente else GRIS_TXT)
        else:
            self.texto(cx, (y0 + y1) / 2, titulo, tam=tam, color=color)
        if refs:
            if ref_pos == 'arriba':
                self.ref(x1, y1 + 0.17, *refs, ha='right', va='bottom')
            else:
                self.ref(x1, y0 - 0.17, *refs, ha='right', va='top')

    def ctrl(self, x, y, nombre, reg, lado='abajo', valor=None, largo=0.7,
             estado=False, tam=9.5):
        """Bit de control (naranja, entra a la caja) o de estado (verde, sale).

        (x, y) es el punto sobre el borde de la caja.
        """
        col = VERDE if estado else NARANJA
        dx, dy = {'abajo': (0, -1), 'arriba': (0, 1), 'izq': (-1, 0), 'der': (1, 0)}[lado]
        x2, y2 = x + dx * largo, y + dy * largo
        if estado:
            self.linea([(x, y), (x2, y2)], color=col, lw=1.2, flecha='->')
        else:
            self.linea([(x2, y2), (x, y)], color=col, lw=1.2, flecha='->')
        etiqueta = nombre if valor is None else f'{nombre} = {valor}'
        if lado == 'abajo':
            self.texto(x2, y2 - 0.08, etiqueta, tam=tam, color=col, va='top')
            self.texto(x2, y2 - 0.42, reg, tam=tam - 1.5, color=GRIS_TXT, va='top')
        elif lado == 'arriba':
            self.texto(x2, y2 + 0.42, etiqueta, tam=tam, color=col, va='bottom')
            self.texto(x2, y2 + 0.08, reg, tam=tam - 1.5, color=GRIS_TXT, va='bottom')
        elif lado == 'izq':
            self.texto(x2 - 0.1, y2 + 0.13, etiqueta, tam=tam, color=col, ha='right', va='bottom')
            self.texto(x2 - 0.1, y2 - 0.05, reg, tam=tam - 1.5, color=GRIS_TXT, ha='right', va='top')
        else:
            self.texto(x2 + 0.1, y2 + 0.13, etiqueta, tam=tam, color=col, ha='left', va='bottom')
            self.texto(x2 + 0.1, y2 - 0.05, reg, tam=tam - 1.5, color=GRIS_TXT, ha='left', va='top')

    def mux(self, x0, y0, y1, ancho, entradas, nombre, reg, valor=None,
            sel='abajo', refs=(), salida=None):
        """Multiplexor (trapecio). entradas: lista de (y, codigo, texto).

        Devuelve el punto de salida (x1, y_salida).
        """
        x1 = x0 + ancho
        inset = min(0.4, (y1 - y0) * 0.18)
        self.poly([(x0, y0), (x1, y0 + inset), (x1, y1 - inset), (x0, y1)])
        for (y, codigo, txt) in entradas:
            self.texto(x0 + 0.08, y, codigo, tam=8.5, color=NARANJA, ha='left')
        ys = (y0 + y1) / 2 if salida is None else salida
        xs = x0 + ancho / 2
        if sel == 'abajo':
            ysel = y0 + inset / 2
            self.ctrl(xs, ysel, nombre, reg, lado='abajo', valor=valor, largo=0.55)
        else:
            ysel = y1 - inset / 2
            self.ctrl(xs, ysel, nombre, reg, lado='arriba', valor=valor, largo=0.55)
        if refs:
            self.ref(x1 + 0.05, y1 - inset + 0.05, *refs, va='bottom')
        return (x1, ys)

    def div(self, x, y, txt, ancho=0.9, alto=0.5, color=NEGRO, tam=9.5):
        """Divisor de frecuencia: caja chica centrada en (x, y)."""
        self.rect(x - ancho / 2, y - alto / 2, x + ancho / 2, y + alto / 2, color=color)
        self.texto(x, y, txt, tam=tam, color=color)
        return (x - ancho / 2, y), (x + ancho / 2, y)

    def compuerta_and(self, x, y, alto=0.62, color=NEGRO):
        """AND (habilitacion de reloj). (x, y) = centro del borde izquierdo.

        Devuelve (entrada_reloj, entrada_habilitacion, salida).
        """
        h = alto / 2
        ancho = alto * 0.55
        pts = [(x + ancho, y + h), (x, y + h), (x, y - h), (x + ancho, y - h)]
        import math
        for k in range(1, 18):
            a = -math.pi / 2 + math.pi * k / 18
            pts.append((x + ancho + h * math.cos(a), y + h * math.sin(a)))
        pts = [(x, y + h), (x, y - h), (x + ancho, y - h)] + \
              [(x + ancho + h * math.cos(-math.pi / 2 + math.pi * k / 18),
                y + h * math.sin(-math.pi / 2 + math.pi * k / 18)) for k in range(1, 18)] + \
              [(x + ancho, y + h)]
        self.poly(pts, color=color)
        return (x, y + h * 0.45), (x, y - h * 0.45), (x + ancho + h, y)

    def conector(self, x, y, txt, hacia='der', color=AZUL, tam=9.5, ancho=None):
        """Conector a otra lamina (pentagono). (x, y) = punta de entrada."""
        w = ancho or (0.17 * len(txt) * tam / 10 + 0.5)
        h = 0.26
        if hacia == 'der':
            pts = [(x, y + h), (x + w, y + h), (x + w + 0.25, y), (x + w, y - h), (x, y - h)]
            cx = x + w / 2 + 0.05
        else:
            pts = [(x, y), (x + 0.25, y + h), (x + w + 0.25, y + h), (x + w + 0.25, y - h), (x + 0.25, y - h)]
            cx = x + 0.25 + w / 2
        self.poly(pts, color=color, fill='#f2f6fd', lw=1.1)
        self.texto(cx, y, txt, tam=tam, color=color)
        return x + w + 0.25

    def valor(self, x, y, txt, ha='left', tam=9):
        """Valor configurado o medido (recuadro amarillo)."""
        w = ancho_texto(txt, tam) + 0.16
        hgt = tam / 36 * 1.25
        x0 = x if ha == 'left' else (x - w if ha == 'right' else x - w / 2)
        self.rect(x0, y - hgt / 2, x0 + w, y + hgt / 2, color=BORDE_VAL, fill=FONDO_VAL,
                  lw=0.8, z=3)
        self.texto(x0 + w / 2, y, txt, tam=tam, color='#5a4300', z=4)

    def nota(self, x, y, txt, tam=9, color=GRIS_TXT, ha='left', va='top'):
        self.texto(x, y, txt, tam=tam, color=color, ha=ha, va=va)

    def dominio(self, x0, y0, x1, y1, titulo, color=GRIS_TXT, tam=10):
        """Region punteada (dominio de alimentacion, placa, etc.)."""
        self.rect(x0, y0, x1, y1, color=color, fill=None, ls='--', lw=1.0, z=0)
        self.texto(x0 + 0.15, y1 - 0.12, titulo, tam=tam, color=color, ha='left', va='top')

    def circulo_num(self, x, y, n, color=MORADO):
        self.segs.append(SegmentCircle((x, y), 0.2, color=color, fill='white', lw=1.1, zorder=6))
        self.texto(x, y, str(n), tam=8.5, color=color, z=7)

    # -- salida -----------------------------------------------------------
    def guardar(self):
        os.makedirs(LAMINAS, exist_ok=True)
        ruta = os.path.join(LAMINAS, self.nombre + '.svg')
        with schemdraw.Drawing(show=False) as d:
            d.config(fontsize=10, font=FUENTE, lw=1.3, color=NEGRO, margin=0.3)
            e = elm.Element()
            e.segments = list(self.segs)
            d.add(e.at((0, 0)))
            for x in self.extras:
                d.add(x)
            d.save(ruta)
        # Las ondas de TimingDiagram traen un clip-path calculado para su
        # posicion original; al moverlas con .at() las recorta mal. Se quita.
        import re
        svg = open(ruta, encoding='utf-8').read()
        svg = re.sub(r' clip-path="url\(#clip\d+\)"', '', svg)
        open(ruta, 'w', encoding='utf-8').write(svg)
        return ruta


# ---------------------------------------------------------------------------
# Lamina 3: arbol de relojes 1/2 (fuentes, PLL, SW, MCO, RTCCLK, IWDG)
# Configuracion mostrada: la del paso 2 (CLK_projects/CLK_CH32V203K8T_v2)
# ---------------------------------------------------------------------------
GRUESO = 2.6   # trazo del camino activo


def lamina_arbol_fuentes():
    h = Hoja('L3_arbol_fuentes')

    # --- HSI -------------------------------------------------------------
    h.caja(3.6, 2.2, 6.6, 4.8, 'HSI RC', 'RC interno · 8 MHz',
           refs=('ds_arbol', 'ds_elec'), usado=True, tam=12)
    h.ctrl(3.6, 4.35, 'HSION', 'CTLR[0]', lado='izq', valor='1')
    h.ctrl(3.6, 3.5, 'HSITRIM[4:0]', 'CTLR[7:3]', lado='izq', valor='16')
    h.linea([(2.9, 2.65), (3.6, 2.65)], color=GRIS, lw=1.2, flecha='->')
    h.texto(2.8, 2.78, 'HSICAL[7:0] = 110', tam=9.5, color=GRIS_TXT, ha='right', va='bottom')
    h.texto(2.8, 2.6, 'CTLR[15:8] · de fábrica', tam=8, color=GRIS_TXT, ha='right', va='top')
    h.ctrl(6.0, 2.2, 'HSIRDY', 'CTLR[1]', lado='abajo', estado=True, largo=0.45)
    h.ref(0.4, 4.95, 'rm_ctlr', 'med_hsi', ha='left', va='bottom')
    # salida HSI y ramas
    h.linea([(6.6, 3.5), (7.4, 3.5)], color=AZUL, lw=GRUESO)
    h.punto(7.4, 3.5)
    h.valor(6.7, 3.12, '≈ 7,96 MHz medido', tam=8.5)
    # HSI -> HSIPRE (directo, entrada 1)
    h.linea([(7.4, 3.5), (9.3, 3.5)], color=AZUL, lw=GRUESO)
    # HSI -> /2 -> HSIPRE (entrada 0)
    h.linea([(7.4, 3.5), (7.4, 4.3), (7.95, 4.3)], color=AZUL)
    h.div(8.4, 4.3, '÷2')
    h.linea([(8.85, 4.3), (9.3, 4.3)], color=AZUL)
    # HSI -> ruta inferior (SW y MCO)
    h.linea([(7.4, 3.5), (7.4, 1.0), (20.4, 1.0), (20.4, 4.9), (21.0, 4.9)], color=AZUL)
    h.texto(13.0, 1.12, 'HSI', tam=9, color=AZUL, va='bottom')

    # --- HSIPRE ----------------------------------------------------------
    s_hsipre = h.mux(9.3, 2.95, 4.85, 0.8, [(4.3, '0', ''), (3.5, '1', '')],
                     'HSIPRE', 'EXTEN_CTR[4]', valor='1', refs=('rm_exten',),
                     salida=3.9)

    # --- HSE y cristal Y1 --------------------------------------------------
    h.caja(3.6, 7.6, 6.6, 10.4, 'HSE OSC', 'cristal de 3 a 25 MHz',
           refs=('ds_arbol', 'ds_elec', 'rm_osc'), usado=True, tam=12)
    # pines
    for (y, nombre, pin) in [(9.75, 'OSC_IN', 'PD0 · pin 2'), (8.25, 'OSC_OUT', 'PD1 · pin 3')]:
        h.rect(3.45, y - 0.08, 3.6, y + 0.08, color=NEGRO, fill=NEGRO)
        h.linea([(1.7, y), (3.45, y)], color=NEGRO, lw=1.2)
        h.texto(3.75, y, nombre, tam=8, color=GRIS_TXT, ha='left')
        h.texto(2.55, y + 0.12, pin, tam=8, color=GRIS_TXT, va='bottom')
    # cristal (simbolo: dos placas y el cuerpo)
    h.linea([(1.7, 9.75), (1.7, 9.25)], color=NEGRO, lw=1.2)
    h.linea([(1.7, 8.25), (1.7, 8.75)], color=NEGRO, lw=1.2)
    h.linea([(1.35, 9.25), (2.05, 9.25)], color=NEGRO, lw=1.6)
    h.linea([(1.35, 8.75), (2.05, 8.75)], color=NEGRO, lw=1.6)
    h.rect(1.45, 8.85, 1.95, 9.15, color=NEGRO, fill='white', lw=1.2)
    h.texto(1.25, 9.0, 'Y1', tam=10, ha='right')
    h.texto(1.25, 8.55, '8 MHz', tam=8.5, color=GRIS_TXT, ha='right')
    h.ref(1.25, 8.2, 'i_y1', 'hw', ha='right', va='top')
    # control y estado
    h.ctrl(4.2, 7.6, 'HSEON', 'CTLR[16]', lado='abajo', valor='1')
    h.ctrl(5.35, 7.6, 'HSEBYP', 'CTLR[18]', lado='abajo', valor='0', largo=1.25)
    h.ctrl(6.25, 7.6, 'HSERDY', 'CTLR[17]', lado='abajo', estado=True, largo=0.45)
    h.ref(4.5, 5.55, 'rm_ctlr', ha='left', va='top')
    # salida HSE y ramas
    h.linea([(6.6, 9.0), (7.4, 9.0)], color=AZUL, lw=GRUESO)
    h.punto(7.4, 9.0)
    h.linea([(7.4, 9.0), (9.3, 9.0)], color=AZUL)
    h.linea([(7.4, 9.0), (7.4, 8.2), (7.95, 8.2)], color=AZUL)
    h.div(8.4, 8.2, '÷2')
    h.linea([(8.85, 8.2), (9.3, 8.2)], color=AZUL)
    # HSE hacia arriba: RTC (grueso) y SW
    h.linea([(7.4, 9.0), (7.4, 11.6)], color=AZUL, lw=GRUESO)
    h.punto(7.4, 11.6)
    h.linea([(7.4, 11.6), (20.4, 11.6), (20.4, 7.6), (21.0, 7.6)], color=AZUL)
    h.texto(13.0, 11.72, 'HSE', tam=9, color=AZUL, va='bottom')

    # --- PLLXTPRE ----------------------------------------------------------
    s_xt = h.mux(9.3, 7.7, 9.5, 0.8, [(9.0, '0', ''), (8.2, '1', '')],
                 'PLLXTPRE', 'CFGR0[17]', valor='0', refs=('rm_cfgr0',),
                 salida=8.6, sel='abajo')

    # --- PLLSRC ------------------------------------------------------------
    h.linea([s_hsipre, (11.2, 3.9)], color=AZUL, lw=GRUESO)
    h.linea([s_xt, (11.2, 8.6)], color=AZUL)
    s_src = h.mux(11.2, 3.4, 9.1, 0.9, [(8.6, '1', ''), (3.9, '0', '')],
                  'PLLSRC', 'CFGR0[16]', valor='0', refs=('rm_cfgr0',),
                  salida=6.25)

    # --- PLL ---------------------------------------------------------------
    h.linea([s_src, (13.2, 6.25)], color=AZUL, lw=GRUESO)
    h.caja(13.2, 5.3, 16.0, 7.2, 'PLL', 'multiplica ×2 … ×18', usado=True, tam=12.5,
           refs=('rm_cfgr0', 'rm_osc', 'rm_pwr'), ref_pos='abajo')
    h.ctrl(14.6, 7.2, 'PLLMUL[3:0]', 'CFGR0[21:18]', lado='arriba', valor='1010 (×12)')
    h.ctrl(13.75, 5.3, 'PLLON', 'CTLR[24]', lado='abajo', valor='1')
    h.ctrl(15.45, 5.3, 'PLLRDY', 'CTLR[25] · "locked"', lado='abajo', estado=True, largo=1.25)
    h.nota(12.3, 2.05, 'PLLSRC, PLLXTPRE y PLLMUL solo se\npueden escribir con PLLON = 0  ' + r('rm_osc'), tam=8.5)
    # salida PLLCLK
    h.linea([(16.0, 6.25), (21.0, 6.25)], color=AZUL, lw=GRUESO)
    h.texto(18.6, 6.37, 'PLLCLK', tam=9, color=AZUL, va='bottom')
    h.valor(17.4, 5.85, '≈ 95,5 MHz')
    h.punto(16.7, 6.25)

    # --- USB: el prescaler se dibuja en la lamina 4 ----------------------------
    h.linea([(16.7, 6.25), (16.7, 9.2), (16.95, 9.2)], color=AZUL)
    h.conector(16.95, 9.2, 'PLLCLK → USBPRE, lámina 4', ancho=3.1, tam=8.5)

    # --- SW (selector del reloj del sistema) ---------------------------------
    s_sw = h.mux(21.0, 4.4, 8.1, 1.0, [(7.6, '01', ''), (6.25, '10', ''), (4.9, '00', '')],
                 'SW[1:0]', 'CFGR0[1:0]', valor='10', refs=('rm_cfgr0', 'ds_arbol'),
                 salida=6.25)
    # estado SWS (sale por arriba)
    h.linea([(21.5, 7.85), (21.5, 8.75)], color=VERDE, lw=1.2, flecha='->')
    h.texto(21.5, 9.2, 'SWS[3:2] = 10', tam=9.5, color=VERDE, va='bottom')
    h.texto(21.5, 8.83, 'CFGR0[3:2]', tam=8, color=GRIS_TXT, va='bottom')
    h.texto(20.55, 7.72, 'HSE', tam=8, color=AZUL, ha='right', va='bottom')
    h.texto(20.55, 5.02, 'HSI', tam=8, color=AZUL, ha='right', va='bottom')
    # salida SYSCLK
    h.linea([s_sw, (24.2, 6.25)], color=AZUL, lw=GRUESO)
    h.punto(24.2, 6.25)
    h.texto(23.1, 6.37, 'SYSCLK', tam=10, color=AZUL, va='bottom')
    h.valor(22.25, 5.85, '96 MHz nominal · ≤ 144 MHz')
    h.conector(24.6, 6.25, 'SYSCLK → lámina 4', ancho=2.6)
    h.linea([(24.2, 6.25), (24.6, 6.25)], color=AZUL, lw=GRUESO)

    # --- CSS ---------------------------------------------------------------
    h.punto(20.4, 11.6)
    h.linea([(20.4, 11.6), (23.4, 11.6), (23.4, 10.9)], color=AZUL, ls='--')
    h.caja(22.6, 10.0, 24.2, 10.9, 'CSS', refs=('rm_osc',), tam=11)
    h.ctrl(24.2, 10.45, 'CSSON', 'CTLR[19]', lado='der', valor='0', largo=0.45)
    h.nota(22.6, 9.85, 'si el HSE falla: apaga HSE y PLL,\nfuerza SW = HSI y genera una NMI', tam=8.5)

    # --- MCO -----------------------------------------------------------------
    h.linea([(24.2, 6.25), (24.2, 3.3), (25.4, 3.3)], color=AZUL)
    h.punto(20.4, 1.0)
    h.linea([(20.4, 1.0), (25.4, 1.0)], color=AZUL)
    h.texto(24.75, 2.55, 'HSE', tam=8, color=AZUL, ha='right')
    h.linea([(24.8, 2.55), (25.4, 2.55)], color=AZUL)
    h.texto(24.75, 1.8, 'PLLCLK ÷ 2', tam=8, color=AZUL, ha='right')
    h.linea([(24.8, 1.8), (25.4, 1.8)], color=AZUL)
    s_mco = h.mux(25.4, 0.6, 3.75, 1.0,
                  [(3.3, '0100', ''), (2.55, '0110', ''), (1.8, '0111', ''), (1.0, '0101', '')],
                  'MCO[3:0]', 'CFGR0[27:24]', valor='0000', sel='abajo',
                  refs=('rm_cfgr0', 'rm_osc'), salida=2.2)
    h.linea([s_mco, (27.3, 2.2)], color=AZUL)
    h.rect(27.3, 2.12, 27.46, 2.28, color=NEGRO, fill=NEGRO)
    h.texto(27.6, 2.35, 'PA8 · pin 18 (MCO)', tam=9.5, ha='left', va='bottom')
    h.texto(27.6, 2.15, 'función alternativa push-pull', tam=8, color=GRIS_TXT, ha='left', va='top')
    h.ref(27.6, 1.65, 'ds_pines', ha='left', va='top')
    h.texto(26.4, 4.0, '0000 = sin salida en los proyectos CLK\n(RelojHSI usó 0101 = HSI)', tam=8, color=GRIS_TXT, va='bottom')

    # --- LSI, LSE, RTCSEL e IWDG (banda superior) ------------------------------
    h.caja(3.6, 16.4, 6.6, 17.9, 'LSI RC', '~40 kHz (25–60 kHz)', refs=('ds_arbol', 'ds_elec'), tam=11.5)
    h.ctrl(3.6, 17.45, 'LSION', 'RSTSCKR[0]', lado='izq')
    h.ctrl(3.6, 16.75, 'LSIRDY', 'RSTSCKR[1]', lado='izq', estado=True)
    h.ref(0.4, 16.0, 'rm_rstsckr', ha='left', va='top')
    h.linea([(6.6, 17.15), (11.4, 17.15)], color=AZUL)
    h.punto(8.0, 17.15)
    h.texto(9.3, 17.27, 'IWDGCLK', tam=9, color=AZUL, va='bottom')
    h.caja(11.4, 16.65, 14.9, 17.65, 'IWDG', 'watchdog independiente', tam=10.5,
           refs=('ds_arbol',))
    h.caja(3.6, 13.6, 6.6, 15.0, 'LSE 32,768 kHz', 'no existe en el LQFP32', ausente=True,
           refs=('ds_pinout',), tam=10.5)
    # entradas del RTCSEL
    h.linea([(8.0, 17.15), (8.0, 16.1), (10.0, 16.1)], color=AZUL)
    h.linea([(6.6, 14.3), (10.0, 14.3)], color=GRIS, ls='--')
    h.linea([(7.4, 11.6), (7.4, 13.3), (8.15, 13.3)], color=AZUL, lw=GRUESO)
    h.div(8.65, 13.3, '÷512', ancho=1.0)
    h.linea([(9.15, 13.3), (10.0, 13.3)], color=AZUL, lw=GRUESO)
    h.texto(8.65, 12.95, '(÷128 en otros lotes)', tam=7.5, color=GRIS_TXT, va='top')
    h.ref(8.65, 12.62, 'rm_bdctlr', 'evt', 'med_hsi', va='top')
    s_rtc = h.mux(10.0, 12.75, 16.55, 1.0,
                  [(16.1, '10', ''), (14.3, '01', ''), (13.3, '11', '')],
                  'RTCSEL[1:0]', 'BDCTLR[9:8] · 00 = sin reloj', valor='11',
                  refs=('rm_bdctlr',), salida=14.7)
    h.linea([s_rtc, (11.8, 14.7)], color=AZUL, lw=GRUESO)
    a_in, a_en, a_out = h.compuerta_and(11.8, 14.7)
    h.linea([(11.97, 13.75), (11.97, 14.39)], color=NARANJA, lw=1.2, flecha='->')
    h.texto(12.4, 13.7, 'RTCEN = 1 · BDCTLR[15]', tam=8.5, color=NARANJA, ha='left', va='top')
    h.linea([a_out, (13.4, 14.7)], color=AZUL, lw=GRUESO)
    h.texto(13.5, 14.82, 'RTCCLK', tam=9, color=AZUL, ha='left', va='bottom')
    h.valor(13.5, 14.37, '15 625 Hz = 8 MHz ÷ 512', tam=8.5)
    h.conector(16.6, 14.7, 'RTCCLK → RTC, lámina 7', ancho=3.4)
    h.linea([(13.4, 14.7), (16.6, 14.7)], color=AZUL, lw=GRUESO)

    # --- recuadro de configuracion -------------------------------------------
    h.rect(21.6, 14.2, 29.6, 17.9, color=GRIS, fill='#fafafa', lw=1.0)
    h.texto(21.85, 17.65, 'Configuración dibujada: paso 2', tam=10.5, ha='left', va='top')
    h.texto(21.85, 17.1,
            'CLK_projects/CLK_CH32V203K8T_v2\n'
            '• reloj del sistema: HSI → PLL ×12 (SW = 10)\n'
            '• HSE encendido solo como regla del RTC\n'
            '• RTC: HSE ÷ 512 = 15 625 Hz\n'
            '• trazo grueso = camino de reloj activo\n'
            '• recuadro amarillo = valor configurado o medido',
            tam=9, color=GRIS_TXT, ha='left', va='top')
    h.ref(29.4, 14.35, 'med_reg', 'med_rtc', ha='right', va='bottom')
    return h.guardar()


# ---------------------------------------------------------------------------
# Lamina 4: arbol de relojes 2/2 (HCLK, SysTick, PCLK1, PCLK2, perifericos)
# ---------------------------------------------------------------------------
def fila_periferico(h, ybus, y, xbus, nombre, sub, bit, reg, usado=False,
                    extra=None, gris=False, clk_txt=None):
    """Rama de un bus de reloj: AND de habilitacion + caja del periferico."""
    col = GRIS if gris else AZUL
    xa = xbus + 1.3
    h.punto(xbus, y, color=col)
    if extra:  # bloque intermedio (prescaler o multiplicador del timer)
        xe0 = xbus + 0.35
        h.linea([(xbus, y), (xe0, y)], color=col)
        h.rect(xe0, y - 0.27, xe0 + 2.05, y + 0.27, color=NEGRO)
        h.texto(xe0 + 1.025, y, extra, tam=7)
        xa = xe0 + 2.3
        h.linea([(xe0 + 2.05, y), (xa, y)], color=col)
    else:
        h.linea([(xbus, y), (xa, y)], color=col)
    _, _, out = h.compuerta_and(xa, y, alto=0.5)
    h.linea([(xa + 0.14, y - 0.55), (xa + 0.14, y - 0.25)], color=NARANJA, lw=1.1, flecha='->', punta=0.14)
    xb = xa + 0.95
    h.linea([out, (xb, y)], color=col)
    h.caja(xb, y - 0.3, xb + 2.6, y + 0.3, nombre, usado=usado, tam=9.5, ausente=gris)
    h.texto(xb + 2.75, y + 0.06, f'{bit} · {reg}', tam=8, color=NARANJA, ha='left', va='bottom')
    if sub:
        h.texto(xb + 2.75, y - 0.02, sub, tam=7.5, color=GRIS_TXT, ha='left', va='top')
    if clk_txt:
        h.texto(xbus + 0.35, y + 0.08, clk_txt, tam=7, color=AZUL, ha='left', va='bottom')


def lamina_arbol_distribucion():
    h = Hoja('L4_arbol_distribucion')

    # --- entrada SYSCLK y HPRE ------------------------------------------------
    h.conector(0.2, 9.5, 'SYSCLK (lámina 3)', ancho=2.3, tam=9)
    h.linea([(2.75, 9.5), (3.3, 9.5)], color=AZUL, lw=GRUESO)
    h.rect(3.3, 9.15, 5.4, 9.85)
    h.texto(4.35, 9.5, 'HPRE ÷1 … ÷512', tam=8.5)
    h.ctrl(4.35, 9.85, 'HPRE[3:0]', 'CFGR0[7:4]', lado='arriba', valor='0000 (÷1)', largo=0.45)
    h.ref(3.3, 8.95, 'rm_cfgr0', 'ds_arbol', ha='left', va='top')
    h.linea([(5.4, 9.5), (6.6, 9.5)], color=AZUL, lw=GRUESO)
    # bus HCLK
    h.linea([(6.6, 8.3), (6.6, 17.2)], color=AZUL, lw=GRUESO)
    h.punto(6.6, 9.5)
    h.texto(6.35, 13.6, 'HCLK ≤ 144 MHz · 96 MHz nominal', tam=9, color=AZUL, rot=90)

    # --- nucleo, FCLK, flash ----------------------------------------------------
    for (y, t, sub, usado) in [(17.2, 'Núcleo · bus HB · SRAM · DMA', 'HCLK', True),
                               (16.1, 'FCLK: reloj libre del núcleo', None, False)]:
        h.punto(6.6, y)
        h.linea([(6.6, y), (8.0, y)], color=AZUL, flecha='->')
        h.caja(8.0, y - 0.35, 13.6, y + 0.35, t, usado=usado, tam=9.5)
    h.punto(6.6, 15.0)
    h.linea([(6.6, 15.0), (7.6, 15.0)], color=AZUL)
    h.div(8.05, 15.0, '÷1/÷2', ancho=0.9)
    h.linea([(8.5, 15.0), (9.0, 15.0)], color=AZUL, flecha='->')
    h.texto(9.1, 15.0, 'interfaz de programación de la flash', tam=8.5, color=GRIS_TXT, ha='left')
    h.ref(13.6, 17.62, 'ds_arbol', 'ds_bloques', ha='right', va='bottom')

    # --- SysTick ------------------------------------------------------------------
    h.punto(6.6, 13.8)
    h.linea([(6.6, 13.8), (9.4, 13.8)], color=AZUL)
    h.punto(7.2, 13.8)
    h.linea([(7.2, 13.8), (7.2, 12.9), (7.65, 12.9)], color=AZUL, lw=GRUESO)
    h.div(8.1, 12.9, '÷8')
    h.linea([(8.55, 12.9), (9.4, 12.9)], color=AZUL, lw=GRUESO)
    s_st = h.mux(9.4, 12.4, 14.3, 0.8, [(13.8, '1', ''), (12.9, '0', '')],
                 'STCLK', 'STK_CTLR[2]', valor='0', refs=('rm_systick',), salida=13.35)
    h.linea([s_st, (11.0, 13.35)], color=AZUL, lw=GRUESO)
    h.caja(11.0, 12.95, 14.6, 13.75, 'SysTick (64 bits)', usado=True, tam=10)
    h.valor(11.0, 12.6, '12 MHz nominal · ≈ 11,94 MHz real', tam=8)
    h.nota(11.0, 12.3, 'Delay_Ms(): MODE = 1 (cuenta hacia abajo),\nCMP = n × SystemCoreClock / 8000  ' + r('sdk'), tam=8)

    # --- PB1: PPRE1 y PCLK1 -----------------------------------------------------
    h.punto(6.6, 10.6)
    h.linea([(6.6, 10.6), (7.6, 10.6)], color=AZUL, lw=GRUESO)
    h.rect(7.6, 10.25, 9.8, 10.95)
    h.texto(8.7, 10.6, 'PPRE1 ÷1 … ÷16', tam=8.5)
    h.ctrl(8.7, 10.25, 'PPRE1[2:0]', 'CFGR0[10:8]', lado='abajo', valor='100 (÷2)', largo=0.4)
    h.linea([(9.8, 10.6), (16.0, 10.6), (16.0, 17.4)], color=AZUL, lw=GRUESO)
    h.texto(12.9, 10.72, 'PCLK1 = 48 MHz', tam=9, color=AZUL, va='bottom')
    h.texto(16.0, 17.55, 'bus PB1 (APB1)', tam=9.5, color=AZUL, va='bottom')
    filas_pb1 = [
        (16.9, 'PWR', 'interfaz de energía · DBP (paso 2)', 'PWREN', 'APB1PCENR[28]', True, None),
        (16.15, 'BKP · RTC', 'registros de respaldo y RTC (paso 2)', 'BKPEN', 'APB1PCENR[27]', True, None),
        (15.4, 'USART2', None, 'USART2EN', 'APB1PCENR[17]', False, None),
        (14.65, 'I2C1', None, 'I2C1EN', 'APB1PCENR[21]', False, None),
        (13.9, 'bxCAN1', None, 'CAN1EN', 'APB1PCENR[25]', False, None),
        (13.15, 'USBD', 'reloj USB aparte: USBCLK', 'USBDEN', 'APB1PCENR[23]', False, None),
        (12.4, 'WWDG', None, 'WWDGEN', 'APB1PCENR[11]', False, None),
        (11.5, 'TIM2 · TIM3 · TIM4', 'TIMxCLK = 96 MHz con PPRE1 = ÷2', 'TIM2/3/4EN', 'APB1PCENR[0/1/2]', False,
         '×1 si PPRE1 = ÷1\nsi no ×2'),
    ]
    for (y, n, sub, bit, reg, usado, extra) in filas_pb1:
        fila_periferico(h, 10.6, y, 16.0, n, sub, bit, reg, usado=usado, extra=extra)
    h.ref(29.9, 17.55, 'rm_apb1', 'ds_bloques', ha='right', va='bottom')

    # --- PB2: PPRE2 y PCLK2 -----------------------------------------------------
    h.punto(6.6, 8.3)
    h.linea([(6.6, 8.3), (7.6, 8.3)], color=AZUL, lw=GRUESO)
    h.rect(7.6, 7.95, 9.8, 8.65)
    h.texto(8.7, 8.3, 'PPRE2 ÷1 … ÷16', tam=8.5)
    h.ctrl(8.7, 7.95, 'PPRE2[2:0]', 'CFGR0[13:11]', lado='abajo', valor='000 (÷1)', largo=0.4)
    h.linea([(9.8, 8.3), (16.0, 8.3), (16.0, 1.2)], color=AZUL, lw=GRUESO)
    h.texto(12.9, 8.42, 'PCLK2 = 96 MHz', tam=9, color=AZUL, va='bottom')
    h.texto(16.25, 8.42, 'bus PB2 (APB2)', tam=9.5, color=AZUL, ha='left', va='bottom')
    filas_pb2 = [
        (7.6, 'GPIOA', 'PA0/PA1 LED · PA8 MCO · PA9 TX', 'IOPAEN', 'APB2PCENR[2]', True, None),
        (6.85, 'GPIOB · GPIOD', 'PB0–PB8 · PD0/PD1', 'IOPBEN/IOPDEN', 'APB2PCENR[3]/[5]', False, None),
        (6.1, 'AFIO', 'funciones alternativas y EXTI', 'AFIOEN', 'APB2PCENR[0]', False, None),
        (5.35, 'USART1', 'printf · BRR = 833 → 115 246 bps', 'USART1EN', 'APB2PCENR[14]', True, None),
        (4.6, 'SPI1', None, 'SPI1EN', 'APB2PCENR[12]', False, None),
        (3.6, 'ADC1 · ADC2', 'ADCCLK ≤ 14 MHz', 'ADC1EN/ADC2EN', 'APB2PCENR[9]/[10]', False,
         'ADCPRE ÷2/4/6/8\nCFGR0[15:14]'),
        (2.35, 'TIM1 (avanzado)', 'ventana de medición (paso 3)', 'TIM1EN', 'APB2PCENR[11]', True,
         '×1 si PPRE2 = ÷1\nsi no ×2'),
    ]
    for (y, n, sub, bit, reg, usado, extra) in filas_pb2:
        fila_periferico(h, 8.3, y, 16.0, n, sub, bit, reg, usado=usado, extra=extra)
    h.ref(29.9, 1.0, 'rm_apb2', 'ds_bloques', 'med_hsi', ha='right', va='bottom')

    # --- USB ------------------------------------------------------------------------
    h.conector(0.2, 5.6, 'PLLCLK (lámina 3)', ancho=2.3, tam=9)
    h.linea([(2.75, 5.6), (3.1, 5.6)], color=AZUL)
    h.rect(3.1, 5.3, 5.2, 5.9)
    h.texto(4.15, 5.6, 'USBPRE ÷1/÷2/÷3', tam=8)
    h.ctrl(4.15, 5.3, 'USBPRE[1:0]', 'CFGR0[23:22]', lado='abajo', valor='01 si PLL = 96 MHz', largo=0.4, tam=8.5)
    a_in, a_en, a_out = h.compuerta_and(5.45, 5.6, alto=0.5)
    h.linea([(5.2, 5.6), (5.45, 5.6)], color=AZUL)
    h.linea([(5.59, 6.25), (5.59, 5.85)], color=NARANJA, lw=1.1, flecha='->')
    h.texto(5.59, 6.3, 'USBDEN', tam=8, color=NARANJA, va='bottom')
    h.linea([a_out, (6.15, 5.6), (6.15, 4.55)], color=AZUL, flecha='->')
    h.texto(6.05, 4.35, 'USBCLK 48 MHz → USBD (bus PB1)', tam=8.5, color=AZUL, ha='right', va='top')
    h.ref(0.2, 7.15, 'rm_cfgr0', ha='left', va='bottom')
    h.nota(0.2, 3.3, 'Con USB, la CPU debe ir a 48, 96\no 144 MHz, y el HSI no alcanza la\nprecisión de USB (±0,25 %)  ' + r('ds_arbol'), tam=8)

    # --- leyenda de la lamina -----------------------------------------------------
    h.nota(0.2, 1.75, 'Cada periférico recibe reloj solo si su bit\nxxxEN = 1 (compuerta AND). Fondo azul = se usa\nen los proyectos CLK.', tam=8)
    return h.guardar()

# ---------------------------------------------------------------------------
# Lamina 0: convenciones (va en la portada)
# ---------------------------------------------------------------------------
def lamina_convenciones():
    h = Hoja('L0_convenciones')
    # caja negra con puertos
    h.caja(0.6, 3.0, 3.0, 4.4, 'BLOQUE', 'caja negra', usado=False, refs=('i_caja',))
    h.ctrl(0.6, 3.95, 'XXXON', 'REG[bit]', lado='izq', valor='1', largo=0.5)
    h.ctrl(2.4, 3.0, 'XXXRDY', 'REG[bit]', lado='abajo', estado=True, largo=0.45)
    h.linea([(3.0, 3.7), (3.9, 3.7)], color=AZUL, flecha='->')
    h.texto(1.8, 5.15, 'Caja negra: solo se dibujan\nlas entradas y salidas que\ndocumenta WCH', tam=8.5, color=GRIS_TXT)
    # mux
    h.mux(5.3, 2.7, 4.6, 0.8, [(4.1, '1', ''), (3.2, '0', '')], 'SEL', 'REG[bits]', valor='0')
    h.linea([(4.7, 4.1), (5.3, 4.1)], color=AZUL)
    h.linea([(4.7, 3.2), (5.3, 3.2)], color=AZUL, lw=GRUESO)
    h.linea([(6.1, 3.65), (6.7, 3.65)], color=AZUL, lw=GRUESO)
    h.texto(5.7, 5.15, 'Multiplexor: el campo SEL\nelige la entrada con ese\ncódigo', tam=8.5, color=GRIS_TXT)
    # divisor y AND
    h.div(8.2, 3.65, '÷N')
    h.linea([(7.5, 3.65), (7.75, 3.65)], color=AZUL)
    _, _, o = h.compuerta_and(9.2, 3.65, alto=0.5)
    h.linea([(8.65, 3.65), (9.2, 3.65)], color=AZUL)
    h.linea([(9.34, 3.0), (9.34, 3.4)], color=NARANJA, lw=1.1, flecha='->')
    h.texto(9.34, 2.95, 'xxxEN', tam=8.5, color=NARANJA, va='top')
    h.linea([o, (10.3, 3.65)], color=AZUL, flecha='->')
    h.texto(8.9, 5.15, 'Divisor de frecuencia y\nhabilitación de reloj (AND)', tam=8.5, color=GRIS_TXT)
    # lineas
    x0, y = 11.6, 5.0
    estilos = [
        (AZUL, 1.3, '-', 'reloj'),
        (AZUL, GRUESO, '-', 'reloj del camino activo'),
        (NARANJA, 1.2, '-', 'control: bit que escribe el software'),
        (VERDE, 1.2, '-', 'estado: bit que escribe el hardware'),
        (MORADO, 1.4, '-', 'datos (UART, SWD)'),
        (ROJO, 1.4, '-', 'alimentación'),
        (GRIS, 1.2, '--', 'no existe en el K8T6 / no se usa'),
    ]
    for i, (c, lw, ls, t) in enumerate(estilos):
        yy = y - i * 0.5
        h.linea([(x0, yy), (x0 + 1.2, yy)], color=c, lw=lw, ls=ls)
        h.texto(x0 + 1.4, yy, t, tam=9, ha='left')
    # otros simbolos
    x1 = 18.6
    h.punto(x1 + 0.3, 5.0)
    h.linea([(x1, 5.0), (x1 + 0.9, 5.0)], color=AZUL)
    h.linea([(x1 + 0.3, 5.0), (x1 + 0.3, 4.75)], color=AZUL)
    h.texto(x1 + 1.1, 5.0, 'punto = conexión; cruce sin punto = sin conexión', tam=9, ha='left')
    h.conector(x1, 4.35, 'A → lámina N', ancho=1.6, tam=8.5)
    h.texto(x1 + 2.1, 4.35, 'la señal continúa en otra lámina', tam=9, ha='left')
    h.valor(x1, 3.75, '15 625 Hz')
    h.texto(x1 + 1.75, 3.75, 'valor configurado o medido', tam=9, ha='left')
    h.ref(x1, 3.2, 'rm_ctlr')
    h.texto(x1 + 0.6, 3.2, 'referencia: número de la tabla del final', tam=9, ha='left')
    h.rect(x1, 2.45, x1 + 0.9, 2.85, fill=FONDO_USO)
    h.texto(x1 + 1.1, 2.65, 'bloque que se usa en los proyectos', tam=9, ha='left')
    h.dominio(x1, 1.55, x1 + 0.9, 2.15, '')
    h.texto(x1 + 1.1, 1.85, 'región: dominio de alimentación o placa', tam=9, ha='left')
    return h.guardar()


# ---------------------------------------------------------------------------
# Lamina 1: el montaje completo (PC, WCH-LinkE, placa, chip como caja negra)
# ---------------------------------------------------------------------------
def pin(h, x, y, num, nombre, lado, nota=None, color=NEGRO):
    """Pin del chip: cuadradito en el borde, numero afuera y nombre adentro."""
    h.rect(x - 0.08, y - 0.08, x + 0.08, y + 0.08, color=color, fill=color)
    if lado == 'izq':
        h.texto(x + 0.2, y, nombre, tam=8.5, ha='left')
        h.texto(x - 0.15, y + 0.1, str(num), tam=7.5, color=GRIS_TXT, ha='right', va='bottom')
    elif lado == 'der':
        h.texto(x - 0.2, y, nombre, tam=8.5, ha='right')
        h.texto(x + 0.15, y + 0.1, str(num), tam=7.5, color=GRIS_TXT, ha='left', va='bottom')
    elif lado == 'arriba':
        h.texto(x, y - 0.2, nombre, tam=8, va='top', rot=0)
        h.texto(x + 0.12, y + 0.12, str(num), tam=7.5, color=GRIS_TXT, ha='left', va='bottom')
    else:
        h.texto(x, y + 0.2, nombre, tam=8, va='bottom')
        h.texto(x + 0.12, y - 0.12, str(num), tam=7.5, color=GRIS_TXT, ha='left', va='top')


def lamina_montaje():
    h = Hoja('L1_montaje')
    # PC
    h.caja(0.4, 5.6, 6.8, 12.6, '', usado=False)
    h.texto(3.6, 12.25, 'PC · Omarchy (Arch Linux)', tam=11.5)
    h.caja(0.8, 9.4, 6.4, 11.4, 'MounRiver Studio II · OpenOCD', 'F7/F8, make flash, depurador', tam=9.5)
    h.caja(0.8, 6.2, 6.4, 8.2, 'Monitor serie', 'picocom o MRS2 · /dev/ttyACM0 · 115 200 8N1', tam=9.5)
    # USB
    h.linea([(6.8, 10.4), (9.6, 10.4)], color=MORADO, lw=1.6, flecha='->')
    h.linea([(9.6, 7.2), (6.8, 7.2)], color=MORADO, lw=1.6, flecha='->')
    h.texto(8.2, 10.55, 'USB · depuración', tam=8.5, color=MORADO, va='bottom')
    h.texto(8.2, 10.25, '1a86:8010 (modo RISC-V)', tam=7.5, color=GRIS_TXT, va='top')
    h.texto(8.2, 7.35, 'USB · CDC serie', tam=8.5, color=MORADO, va='bottom')
    h.texto(8.2, 7.05, '/dev/ttyACM0 · en Windows: COMx', tam=7.5, color=GRIS_TXT, va='top')
    # WCH-LinkE
    h.caja(9.6, 5.6, 13.2, 12.6, '', usado=False)
    h.texto(11.1, 12.2, 'WCH-LinkE', tam=11.5)
    h.texto(11.1, 11.75, 'R0-1v3 · firmware 2.18', tam=8, color=GRIS_TXT)
    h.texto(11.4, 9.0, 'puente\nUSB ↔ SWD\nUSB ↔ UART', tam=9, color=GRIS_TXT)
    puertos_link = [(11.0, 'SWDIO'), (10.3, 'SWCLK'), (8.6, 'RX')]
    for (y, n) in puertos_link:
        h.texto(13.05, y, n, tam=8.5, ha='right')
    h.texto(12.7, 12.45, '3V3', tam=8.5, va='top')
    h.texto(12.7, 5.75, 'GND', tam=8.5, va='bottom')
    h.ref(13.2, 12.75, 'link', 'hw', ha='right', va='bottom')
    # placa
    h.dominio(15.0, 0.4, 30.4, 13.9, 'Placa CH32V203K-R0-1v0 (EVT de WCH)')
    h.ref(30.3, 14.05, 'hw', ha='right', va='bottom')
    # chip
    cx0, cy0, cx1, cy1 = 19.0, 3.6, 24.6, 11.8
    h.rect(cx0, cy0, cx1, cy1, fill=FONDO_USO, lw=1.6)
    h.texto((cx0 + cx1) / 2, 8.2, 'CH32V203K8T6', tam=13)
    h.texto((cx0 + cx1) / 2, 7.65, 'LQFP32 · QingKe V4B', tam=9, color=GRIS_TXT)
    h.texto((cx0 + cx1) / 2, 7.25, 'caja negra: láminas 2 a 8', tam=8, color=GRIS_TXT)
    h.ref(cx1, cy1 + 0.17, 'ds_pinout', 'ds_pines', 'ds_recursos', ha='right', va='bottom')
    # pines lado izquierdo (hacia el Link)
    izq = [(11.0, 23, 'PA13 · SWDIO'), (10.3, 24, 'PA14 · SWCLK'), (8.6, 19, 'PA9 · USART1_TX'),
           (6.4, 4, 'NRST'), (5.2, 31, 'PB8 · BOOT0'), (9.4, 20, 'PA10 · USART1_RX')]
    for (y, n, t) in izq:
        pin(h, cx0, y, n, t, 'izq')
    # cables Link -> chip
    h.linea([(13.2, 11.0), (cx0, 11.0)], color=MORADO, lw=1.6)
    h.linea([(13.2, 10.3), (cx0, 10.3)], color=MORADO, lw=1.6, flecha='->')
    h.linea([(cx0, 8.6), (13.2, 8.6)], color=MORADO, lw=1.6, flecha='->')
    h.texto(16.1, 11.12, 'SWD (SDI de WCH)', tam=8.5, color=MORADO, va='bottom')
    h.texto(16.1, 8.72, 'printf → 115 200 bps', tam=8.5, color=MORADO, va='bottom')
    h.texto(16.1, 9.52, 'RX: sin conectar', tam=7.5, color=GRIS_TXT, va='bottom')
    h.linea([(17.2, 9.4), (cx0, 9.4)], color=GRIS, ls='--')
    # alimentacion
    h.linea([(12.7, 12.6), (12.7, 13.1), (22.6, 13.1)], color=ROJO, lw=1.5)
    for x in (20.0, 21.3, 22.6):
        h.linea([(x, 13.1), (x, cy1)], color=ROJO, lw=1.5)
    for (x, n, t) in [(20.0, 1, 'VDD'), (21.3, 17, 'VDD'), (22.6, 5, 'VDDA')]:
        pin(h, x, cy1, n, t, 'arriba')
    h.texto(13.3, 12.95, '3V3 desde el WCH-LinkE (USB-C de la placa desconectado)', tam=8, color=ROJO, ha='left', va='top')
    h.linea([(12.7, 5.6), (12.7, 1.0), (24.0, 1.0)], color=NEGRO, lw=1.5)
    for (x, n) in [(23.2, 16), (24.0, 32)]:
        h.linea([(x, 1.0), (x, cy0)], color=NEGRO, lw=1.5)
        pin(h, x, cy0, n, 'VSS', 'abajo')
    h.texto(15.2, 1.12, 'GND', tam=8.5, ha='left', va='bottom')
    # cristal
    for (x, n, t) in [(20.0, 2, 'OSC_IN\nPD0'), (21.4, 3, 'OSC_OUT\nPD1')]:
        pin(h, x, cy0, n, t, 'abajo')
        h.linea([(x, cy0), (x, 2.6)], color=NEGRO, lw=1.2)
    h.linea([(20.0, 2.6), (20.45, 2.6)], color=NEGRO, lw=1.2)
    h.linea([(21.4, 2.6), (20.95, 2.6)], color=NEGRO, lw=1.2)
    h.linea([(20.45, 2.3), (20.45, 2.9)], color=NEGRO, lw=1.6)
    h.linea([(20.95, 2.3), (20.95, 2.9)], color=NEGRO, lw=1.6)
    h.rect(20.55, 2.4, 20.85, 2.8, fill='white', lw=1.2)
    h.texto(20.7, 2.15, 'Y1 · 8 MHz', tam=8.5, va='top')
    h.ref(20.7, 1.75, 'i_y1', va='top', ha='center')
    # NRST y BOOT0
    h.linea([(cx0, 6.4), (17.6, 6.4)], color=NEGRO, lw=1.2)
    h.caja(15.9, 6.05, 17.6, 6.75, 'S1 RST', tam=8.5)
    h.linea([(cx0, 5.2), (17.3, 5.2)], color=GRIS, lw=1.2)
    h.texto(17.25, 5.33, 'BOOT0 en header P2', tam=7.5, color=GRIS_TXT, ha='right', va='bottom')
    # pines lado derecho
    der = [(11.0, 6, 'PA0'), (10.3, 7, 'PA1'), (8.6, 18, 'PA8 · MCO'), (6.8, 21, 'PA11 · USB D−'),
           (6.1, 22, 'PA12 · USB D+')]
    for (y, n, t) in der:
        pin(h, cx1, y, n, t, 'der')
    for (y, t) in [(11.0, 'LED1'), (10.3, 'LED2')]:
        h.linea([(cx1, y), (26.6, y)], color=NEGRO, lw=1.2)
        h.caja(26.6, y - 0.27, 28.4, y + 0.27, t + ' + R', tam=8.5)
    h.texto(27.5, 11.55, 'jumpers en el header P1', tam=7.5, color=GRIS_TXT, va='bottom')
    h.linea([(cx1, 8.6), (26.6, 8.6)], color=AZUL, lw=1.2, ls='--')
    h.texto(26.7, 8.6, 'header P1 (libre)', tam=8, color=GRIS_TXT, ha='left')
    h.linea([(cx1, 6.8), (26.6, 6.8)], color=GRIS, ls='--')
    h.linea([(cx1, 6.1), (26.6, 6.1)], color=GRIS, ls='--')
    h.caja(26.6, 5.85, 28.6, 7.05, 'USB-C (P7)', 'sin usar', ausente=True, tam=8.5)
    h.nota(25.0, 4.9, 'No existen en el LQFP32: VBAT,\nPC13–PC15, OSC32 (LSE)  ' + r('ds_pinout'), tam=8)
    return h.guardar()


# ---------------------------------------------------------------------------
# Lamina 2: arquitectura interna del K8T6 (Fig. 2-1 del datasheet, filtrada)
# ---------------------------------------------------------------------------
def lamina_arquitectura():
    h = Hoja('L2_arquitectura')
    # nucleo
    h.rect(0.6, 12.4, 7.6, 16.8, fill=FONDO_USO, lw=1.6)
    h.texto(4.1, 16.35, 'Núcleo RISC-V QingKe V4B', tam=11.5)
    h.texto(4.1, 15.85, 'RV32IMAC · HCLK hasta 144 MHz', tam=8.5, color=GRIS_TXT)
    h.caja(0.9, 12.7, 2.9, 13.6, 'SDI', 'depuración', tam=9, usado=True)
    h.caja(3.1, 12.7, 5.1, 13.6, 'PFIC', 'interrupciones', tam=9)
    h.caja(5.3, 12.7, 7.3, 13.6, 'SysTick', '64 bits', tam=9, usado=True)
    h.caja(0.9, 14.0, 7.3, 15.3, 'unidad de ejecución', 'I-code · D-code · bus del sistema', tam=9)
    h.ref(7.6, 16.95, 'ds_bloques', 'ds_recursos', ha='right', va='bottom')
    h.linea([(-0.6, 13.15), (0.9, 13.15)], color=MORADO, lw=1.4, flecha='->')
    h.texto(-0.6, 13.3, 'PA13/PA14', tam=8, color=MORADO, ha='left', va='bottom')
    # memorias
    h.linea([(7.6, 15.6), (9.6, 15.6)], color=NEGRO, lw=1.4, flecha='->')
    h.texto(8.6, 15.72, 'I/D-code', tam=7.5, color=GRIS_TXT, va='bottom')
    h.caja(9.6, 15.1, 14.2, 16.1, 'FLASH CTRL · Flash 64 KB', usado=True, tam=9.5)
    h.linea([(7.6, 14.3), (9.6, 14.3)], color=NEGRO, lw=1.4, flecha='->')
    h.texto(8.6, 14.42, 'bus sistema', tam=7.5, color=GRIS_TXT, va='bottom')
    h.caja(9.6, 13.8, 14.2, 14.8, 'Matriz de buses · SRAM 20 KB', usado=True, tam=9.5)
    h.caja(9.6, 12.5, 14.2, 13.4, 'DMA', tam=9.5)
    # bus HB
    h.linea([(8.8, 1.2), (8.8, 14.3)], color=NEGRO, lw=3.0)
    h.texto(8.55, 6.0, 'bus HB (AHB) · HCLK ≤ 144 MHz', tam=9, color=NEGRO, rot=90)
    h.punto(8.8, 14.3, color=NEGRO)
    for (y, t, sub, usado) in [(11.4, 'RCC', 'relojes y resets: láminas 3 y 4', True),
                               (9.6, 'puente HB → PB2', None, False),
                               (6.0, 'puente HB → PB1', None, False)]:
        h.linea([(8.8, y), (9.6, y)], color=NEGRO, lw=1.4)
        h.caja(9.6, y - 0.45, 14.2, y + 0.45, t, sub, usado=usado, tam=9.5)
    h.linea([(8.8, 2.6), (9.6, 2.6)], color=NEGRO, lw=1.4)
    h.caja(9.6, 2.0, 14.2, 3.2, 'OPA1 · OPA2', 'amplificadores operacionales', tam=9.5)
    # bus PB2
    h.linea([(14.2, 9.6), (15.6, 9.6), (15.6, 16.6)], color=NEGRO, lw=2.4)
    h.linea([(15.6, 9.6), (15.6, 7.05)], color=NEGRO, lw=2.4)
    h.texto(15.6, 16.75, 'bus PB2 · PCLK2 = 96 MHz', tam=9, color=AZUL, va='bottom')
    pb2 = [('EXTI · AFIO', 'interrupciones externas', False),
           ('GPIOA', 'PA0–PA15', True), ('GPIOB', 'PB0, PB1, PB3–PB8', False),
           ('GPIOD', 'PD0, PD1 (OSC_IN/OUT)', False), ('SPI1', None, False),
           ('USART1', 'printf por PA9', True), ('TIM1', 'timer avanzado (paso 3)', True),
           ('ADC1 · ADC2', 'TKey, sensor de temperatura', False)]
    y = 15.9
    for (t, sub, usado) in pb2:
        h.linea([(15.6, y), (16.2, y)], color=NEGRO, lw=1.3)
        h.caja(16.2, y - 0.45, 21.4, y + 0.45, t, sub, usado=usado, tam=9.5)
        y -= 1.2
    # bus PB1
    h.linea([(14.2, 6.0), (22.6, 6.0)], color=NEGRO, lw=2.4)
    h.linea([(22.6, 1.2), (22.6, 16.6)], color=NEGRO, lw=2.4)
    h.texto(22.6, 16.75, 'bus PB1 · PCLK1 = 48 MHz', tam=9, color=AZUL, va='bottom')
    pb1 = [('TIM2 · TIM3 · TIM4', 'timers generales 16 bits', False), ('USART2', None, False),
           ('I2C1', None, False), ('bxCAN1', None, False), ('USBD', 'USB 2.0 FS dispositivo', False),
           ('WWDG', None, False), ('IWDG', 'reloj LSI', False),
           ('PWR', 'DBP: escritura del respaldo', True), ('BKP · RTC', 'dominio de respaldo (lámina 7)', True)]
    y = 15.9
    for (t, sub, usado) in pb1:
        h.linea([(22.6, y), (23.2, y)], color=NEGRO, lw=1.3)
        h.caja(23.2, y - 0.45, 28.4, y + 0.45, t, sub, usado=usado, tam=9.5)
        y -= 1.2
    h.ref(28.4, 16.75, 'ds_bloques', 'rm_apb1', 'rm_apb2', ha='right', va='bottom')
    # lo que no existe
    h.rect(0.6, 1.2, 7.6, 6.2, color=GRIS, fill='#f6f6f6', ls='--')
    h.texto(4.1, 5.85, 'Del CH32V203 que NO tiene el K8T6', tam=9.5, color=GRIS_TXT)
    h.texto(0.85, 5.35,
            '• USBHD / USBFS (host)\n• TIM5 de 32 bits\n• USART3, UART4\n• SPI2, I2C2\n'
            '• pines PC13–PC15, VBAT\n• LSE (OSC32_IN/OUT), TAMPER\n• Ethernet',
            tam=8.5, color=GRIS_TXT, ha='left', va='top')
    h.ref(7.5, 1.35, 'ds_recursos', 'ds_pinout', ha='right', va='bottom')
    h.nota(0.6, 11.6, 'Fondo azul: bloques que usan\nlos proyectos CLK y Blink.\nRelojes de cada bus: lámina 4.', tam=8.5)
    return h.guardar()


# ---------------------------------------------------------------------------
# Lamina 5: registros de control dibujados bit a bit
# ---------------------------------------------------------------------------
TIPO_FILL = {'ctl': '#fbe3cc', 'sts': '#d8eed9', 'ro': '#e6e6e6', 'res': 'white', 'na': '#f3f3f3'}
TIPO_COL = {'ctl': NARANJA, 'sts': VERDE, 'ro': GRIS_TXT, 'res': GRIS, 'na': GRIS}


def registro(h, x, y, nombre, direccion, campos, valores, ref, wb=0.86, hc=1.25):
    """Dibuja un registro de 32 bits en una fila (31 a la izquierda).

    campos: lista de (msb, lsb, nombre, tipo). valores: lista de (etiqueta, int).
    """
    h.texto(x, y + 0.55, nombre, tam=11.5, ha='left', va='bottom')
    h.texto(x + 0.1 + ancho_texto(nombre, 11.5) + 0.2, y + 0.58, direccion, tam=8.5,
            color=GRIS_TXT, ha='left', va='bottom')
    h.ref(x + 32 * wb, y + 0.58, *ref, ha='right', va='bottom')
    def xb(bit):  # borde izquierdo de la celda del bit
        return x + (31 - bit) * wb
    for b in range(32):
        h.texto(xb(b) + wb / 2, y + 0.1, str(b), tam=6.5, color=GRIS_TXT, va='bottom')
    for (msb, lsb, n, tipo) in campos:
        x0, x1 = xb(msb), xb(lsb) + wb
        h.rect(x0, y - hc, x1, y, color=NEGRO, fill=TIPO_FILL[tipo], lw=1.0)
        for b in range(lsb + 1, msb + 1):  # divisiones finas entre bits
            h.linea([(xb(b) + wb, y - 0.12), (xb(b) + wb, y)], color=GRIS, lw=0.6)
        ancho = msb - lsb + 1
        col = TIPO_COL[tipo]
        if ancho >= 3 or (ancho == 2 and len(n) <= 4):
            h.texto((x0 + x1) / 2, y - hc / 2, n, tam=min(8.5, ajustar(n, x1 - x0 - 0.1)), color=col)
        else:
            h.texto((x0 + x1) / 2, y - hc / 2, n, tam=min(7.5, ajustar(n, hc - 0.1)), color=col, rot=90)
    # filas de valores
    for i, (etq, v) in enumerate(valores):
        yy = y - hc - 0.32 - i * 0.36
        h.texto(x - 0.15, yy, etq, tam=8, color=GRIS_TXT, ha='right')
        for b in range(32):
            bit = (v >> b) & 1
            otro = valores[0][1] if i else None
            dif = otro is not None and ((otro >> b) & 1) != bit
            h.texto(xb(b) + wb / 2, yy, str(bit), tam=8.5, color=ROJO if dif else NEGRO)
        h.texto(x + 32 * wb + 0.15, yy, f'0x{v:08X}', tam=8.5, color=NEGRO, ha='left')


def lamina_registros():
    h = Hoja('L5_registros')
    x = 3.4
    ctlr = [(31, 30, 'res.', 'res'), (29, 26, 'PLL2/PLL3: solo D8C', 'na'),
            (25, 25, 'PLLRDY', 'sts'), (24, 24, 'PLLON', 'ctl'), (23, 20, 'res.', 'res'),
            (19, 19, 'CSSON', 'ctl'), (18, 18, 'HSEBYP', 'ctl'), (17, 17, 'HSERDY', 'sts'),
            (16, 16, 'HSEON', 'ctl'), (15, 8, 'HSICAL[7:0] (fábrica)', 'ro'),
            (7, 3, 'HSITRIM[4:0]', 'ctl'), (2, 2, 'res.', 'res'), (1, 1, 'HSIRDY', 'sts'),
            (0, 0, 'HSION', 'ctl')]
    registro(h, x, 16.4, 'RCC_CTLR', '0x40021000', ctlr,
             [('1a · HSE', 0x03036E83), ('1b · HSI', 0x03006E83), ('reset', 0x00006E83)],
             ('rm_ctlr', 'med_reg'))
    cfgr0 = [(31, 28, 'ADC/ETH (ver RM)', 'na'), (27, 24, 'MCO[3:0]', 'ctl'),
             (23, 22, 'USBPRE', 'ctl'), (21, 18, 'PLLMUL[3:0]', 'ctl'), (17, 17, 'PLLXTPRE', 'ctl'),
             (16, 16, 'PLLSRC', 'ctl'), (15, 14, 'ADCPRE', 'ctl'), (13, 11, 'PPRE2', 'ctl'),
             (10, 8, 'PPRE1', 'ctl'), (7, 4, 'HPRE[3:0]', 'ctl'), (3, 2, 'SWS', 'sts'),
             (1, 0, 'SW', 'ctl')]
    registro(h, x, 11.0, 'RCC_CFGR0', '0x40021004', cfgr0,
             [('1a · HSE', 0x0029040A), ('1b · HSI', 0x0028040A), ('reset', 0x00000000)],
             ('rm_cfgr0', 'med_reg'))
    bd = [(31, 17, 'reservado', 'res'), (16, 16, 'BDRST', 'ctl'), (15, 15, 'RTCEN', 'ctl'),
          (14, 10, 'reservado', 'res'), (9, 8, 'RTCSEL', 'ctl'), (7, 3, 'reservado', 'res'),
          (2, 0, 'LSE (no existe)', 'na')]
    registro(h, x, 5.6, 'RCC_BDCTLR', '0x40021020', bd,
             [('paso 2', 0x00008300)], ('rm_bdctlr', 'med_rtc'))
    # leyenda de tipos
    lx, ly = 3.4, 1.55
    for i, (t, txt) in enumerate([('ctl', 'control (lo escribe el software)'),
                                  ('sts', 'estado (lo escribe el hardware)'),
                                  ('ro', 'solo lectura, de fábrica'),
                                  ('na', 'no aplica al CH32V20x_D6'),
                                  ('res', 'reservado')]):
        xx = lx + i * 5.6
        h.rect(xx, ly - 0.2, xx + 0.5, ly + 0.2, fill=TIPO_FILL[t], lw=0.9)
        h.texto(xx + 0.65, ly, txt, tam=8.5, ha='left')
    h.texto(lx, 0.9, 'En rojo, los bits que cambian respecto de la primera fila (1a · HSE): '
            'en RCC_CTLR, HSEON y HSERDY; en RCC_CFGR0, PLLSRC. El cuarto bit que cambia, '
            'HSIPRE, está en EXTEN_CTR (0x40023800, bit 4).', tam=8.5, color=GRIS_TXT, ha='left')
    return h.guardar()

# ---------------------------------------------------------------------------
# Lamina 6: secuencia de arranque como formas de onda (estilo WaveDrom)
# ---------------------------------------------------------------------------
def lamina_secuencia():
    h = Hoja('L6_secuencia')
    # pasos de la traza del 1c (CLK_CH32V203K8T_v1c): cada columna es un paso,
    # no un tiempo a escala
    onda = {'signal': [
        {'name': 'paso de la traza', 'wave': '========', 'data': ['0', '1', '2', '3', '4', '5', '6', '7']},
        {'name': 'código', 'wave': '=.......', 'data': ['SetSysClockTo96_HSI()  (antes: reset → startup → SystemInit)']},
        {'name': 'HSION', 'wave': '1.......'},
        {'name': 'HSIRDY', 'wave': '1.......'},
        {'name': 'HSEON', 'wave': '0.......'},
        {'name': 'HSIPRE', 'wave': '01......'},
        {'name': 'PPRE1', 'wave': '=.=.....', 'data': ['000', '100 (÷2)']},
        {'name': 'PLLSRC', 'wave': '0.......'},
        {'name': 'PLLMUL', 'wave': '=..=....', 'data': ['0000', '1010 (×12)']},
        {'name': 'PLLON', 'wave': '0...1...', 'node': '....A...'},
        {'name': 'PLLRDY', 'wave': '0....1..', 'node': '.....B..'},
        {'name': 'SW', 'wave': '=.....=.', 'data': ['00 HSI', '10 PLL']},
        {'name': 'SWS', 'wave': '=.....=.', 'data': ['00', '10']},
        {'name': 'SYSCLK', 'wave': '=.....=.', 'data': ['HSI 8 MHz', 'PLL 96 MHz']},
    ], 'edge': ['A~>B 184 vueltas'], 'config': {'hscale': 2}}
    td = logic.TimingDiagram(onda, yheight=0.42, ygap=0.38, risetime=0.1,
                             fontsize=12, datafontsize=10.5, namecolor=NEGRO,
                             edgecolor=VERDE, grid=True, gridcolor='#dddddd')
    h.extras.append(td.at((3.2, 12.0)))
    h.texto(0.2, 13.05, 'Reloj del sistema desde el HSI (proyecto v1c, medido con la traza)', tam=13, ha='left', va='bottom')
    h.ref(0.2, 12.75, 'med_reg', 'sdk', 'rm_ctlr', 'rm_cfgr0', 'rm_exten', ha='left', va='bottom')
    h.nota(0.2, 0.75,
           'Pasos: 0 inicio de SetSysClockTo96_HSI() · 1 HSIPRE = 1 · 2 prescalers · 3 PLLSRC y PLLMUL · '
           '4 PLLON = 1 · 5 PLLRDY = 1 · 6 SW = PLL · 7 SWS = PLL.\n'
           'Las columnas son pasos de la secuencia, no tiempos a escala. Entre los pasos 4 y 5 el while '
           'de espera dio 184 vueltas con la CPU a 8 MHz; el PLL tarda ≤ 200 µs en engancharse ' + r('ds_elec') + '.\n'
           'Con el cristal (1a) la secuencia agrega al principio HSEON = 1 y la espera de HSERDY (~2,5 ms '
           + r('ds_elec') + '), y usa PLLSRC = 1 y HSIPRE = 0 ' + r('sdk') + '.',
           tam=8.5, ha='left', va='top')
    return h.guardar()


# ---------------------------------------------------------------------------
# Lamina 7: dominios de alimentacion, dominio de respaldo y RTC
# ---------------------------------------------------------------------------
def lamina_rtc():
    h = Hoja('L7_respaldo_rtc')
    # dominios de alimentacion (izquierda)
    h.texto(0.3, 16.6, 'Dominios de alimentación', tam=11.5, ha='left', va='bottom')
    h.ref(5.6, 16.62, 'rm_pwr', ha='left', va='bottom')
    h.dominio(0.3, 12.6, 7.4, 16.3, 'dominio VDD (3,3 V)')
    h.caja(0.6, 14.4, 3.7, 15.6, 'E/S', 'pines GPIO', tam=9.5)
    h.caja(3.9, 14.4, 7.1, 15.6, 'regulador', 'alimenta el núcleo', tam=9.5)
    h.caja(0.6, 12.9, 7.1, 14.0, 'circuito de standby', 'lógica de despertar, IWDG', tam=9.5)
    h.dominio(0.3, 9.1, 7.4, 12.2, 'núcleo (sale del regulador)')
    h.caja(0.6, 9.4, 7.1, 11.3, 'CPU · memorias', 'periféricos digitales', tam=9.5, usado=True)
    h.dominio(0.3, 5.6, 7.4, 8.7, 'dominio VDDA')
    h.caja(0.6, 5.9, 7.1, 7.8, 'ADC · OPA · reset · PLL', 'el PLL va con la alimentación analógica', tam=9.5)
    h.dominio(0.3, 0.4, 7.4, 5.2, 'dominio de respaldo', color=MORADO)
    h.caja(0.6, 3.1, 7.1, 4.3, 'registros BKP · RCC_BDCTLR', 'RTC (a la derecha)', tam=9.5, usado=True)
    h.caja(0.6, 0.7, 7.1, 1.8, 'LSE 32,768 kHz', 'no existe en el LQFP32', ausente=True, tam=9.5)
    h.nota(0.6, 2.85, 'Sin pin VBAT en el LQFP32: se asume\nunido a VDD por dentro ' + r('i_vbat'), tam=8)
    # RTC (derecha) segun Fig. 6-1
    h.texto(9.0, 16.6, 'RTC (Fig. 6-1 del manual) y los 8 pasos de rtc_init()', tam=11.5, ha='left', va='bottom')
    h.ref(19.0, 16.62, 'rm_rtc', 'sdk', ha='left', va='bottom')
    # bus PB1 e interfaz
    h.linea([(9.0, 15.6), (29.6, 15.6)], color=NEGRO, lw=3.0)
    h.texto(29.6, 15.75, 'bus PB1', tam=9, ha='right', va='bottom')
    h.caja(9.0, 13.4, 29.6, 14.6, 'interfaz PB1 del RTC', 'PCLK1 · RSF: registros sincronizados · RTOFF: última escritura terminada · CNF: modo configuración', tam=10, usado=True)
    h.linea([(19.3, 15.6), (19.3, 14.6)], color=NEGRO, lw=1.6)
    # compuerta DBP
    h.texto(9.0, 12.9, 'PWR_CTLR.DBP: si vale 0, el dominio de respaldo no se puede escribir', tam=9, color=NARANJA, ha='left', va='bottom')
    h.ref(23.0, 12.92, 'rm_pwr', ha='left', va='bottom')
    h.dominio(9.0, 2.0, 29.6, 12.6, 'dominio de respaldo: no se borra con el reset ni al flashear', color=MORADO)
    # RCC_BDCTLR
    h.caja(9.4, 9.6, 14.2, 11.4, 'RCC_BDCTLR', 'BDRST · RTCEN · RTCSEL', tam=10.5, usado=True, refs=('rm_bdctlr',))
    # cadena del RTC
    h.conector(9.4, 7.6, 'RTCCLK (lámina 3)', ancho=2.6, tam=9)
    h.linea([(12.25, 7.6), (13.0, 7.6)], color=AZUL, lw=GRUESO)
    h.caja(13.0, 6.8, 16.4, 8.4, 'RTC_PRL / RTC_DIV', 'prescaler de 20 bits', tam=10, usado=True)
    h.ctrl(14.7, 6.8, 'RTC_PSCR', 'prescaler = 0 → ÷1', lado='abajo', valor='0', largo=0.45)
    h.linea([(16.4, 7.6), (18.2, 7.6)], color=AZUL, lw=GRUESO)
    h.texto(17.3, 7.72, 'TR_CLK', tam=9, color=AZUL, va='bottom')
    h.valor(16.5, 7.25, '15 625 Hz', tam=8.5)
    h.caja(18.2, 6.8, 21.4, 8.4, 'RTC_CNT', 'contador de 32 bits', tam=10.5, usado=True)
    h.linea([(21.4, 7.6), (22.6, 7.6)], color=NEGRO, lw=1.3)
    h.caja(22.6, 7.1, 23.6, 8.1, '=', tam=12)
    h.caja(22.2, 4.6, 24.0, 5.6, 'RTC_ALRM', tam=9)
    h.linea([(23.1, 5.6), (23.1, 7.1)], color=NEGRO, lw=1.3)
    h.caja(25.0, 6.2, 29.2, 9.4, 'banderas', tam=10.5)
    h.texto(27.1, 7.2, 'SECF: segundo\nOWF: desborde\nALRF: alarma\n→ interrupción (PFIC)', tam=8.5, color=GRIS_TXT)
    h.linea([(23.6, 7.6), (25.0, 7.6)], color=NEGRO, lw=1.3, flecha='->')
    h.linea([(21.0, 8.4), (21.0, 9.0), (25.0, 9.0)], color=NEGRO, lw=1.0, flecha='->')
    h.texto(23.0, 9.12, 'segundo / desborde', tam=7.5, color=GRIS_TXT, va='bottom')
    # lectura del contador por la CPU
    h.linea([(19.8, 8.4), (19.8, 13.4)], color=MORADO, lw=1.5, flecha='->')
    h.texto(19.95, 10.9, 'RTC_GetCounter()\nlee CNTH:CNTL', tam=8.5, color=MORADO, ha='left')
    # pasos de rtc_init()
    pasos = [
        (1, 9.3, 15.95, 'PWREN, BKPEN = 1 · APB1PCENR[28]/[27]: reloj de las interfaces'),
        (2, 9.3, 12.75, ''),
        (3, 9.65, 11.55, ''),
        (4, 9.75, 7.95, ''),
        (5, 13.0, 9.95, ''),
        (6, 13.6, 9.45, ''),
        (7, 9.25, 14.0, ''),
        (8, 16.75, 6.1, ''),
    ]
    for (n, x, y, _t) in pasos:
        h.circulo_num(x, y, n)
    h.texto(9.4, 5.5,
            '① PWREN y BKPEN = 1 (reloj de PWR y BKP)\n'
            '② DBP = 1 (abre el dominio de respaldo)\n'
            '③ BDRST: reset del dominio (RTCSEL es de una sola vez)\n'
            '④ HSEON = 1 y esperar HSERDY (el cristal, lámina 3)\n'
            '⑤ RTCSEL = 11 (HSE ÷ 512)\n'
            '⑥ RTCEN = 1\n'
            '⑦ esperar RSF y RTOFF\n'
            '⑧ RTC_PSCR = 0 y esperar RTOFF',
            tam=8.5, color=MORADO, ha='left', va='top')
    h.valor(17.0, 3.3, 'paso 2: RCC_BDCTLR = 0x00008300 · RTCSEL = 3 · RTCEN = 1', tam=8.5)
    h.ref(17.0, 2.85, 'med_rtc', ha='left', va='top')
    return h.guardar()


# ---------------------------------------------------------------------------
# Lamina 8: el montaje de medicion del paso 2
# ---------------------------------------------------------------------------
def lamina_medicion():
    h = Hoja('L8_medicion')
    # dominio HSI
    h.dominio(0.3, 9.4, 14.6, 16.4, 'dominio del HSI (todo hereda su error)', color=AZUL)
    cadena = [(0.7, 'HSI', '≈ 7 961 560 Hz'), (3.4, 'PLL ×12', '≈ 95,54 MHz'),
              (6.1, 'HCLK ÷ 8', '≈ 11,94 MHz'), (8.8, 'SysTick', 'cuenta 12 000 000')]
    for (x, t, v) in cadena:
        h.caja(x, 13.6, x + 2.2, 14.8, t, usado=True, tam=10.5)
        h.valor(x + 1.1, 13.25, v, ha='center', tam=8)
        if x > 1:
            h.linea([(x - 0.5, 14.2), (x, 14.2)], color=AZUL, lw=GRUESO, flecha='->')
    h.linea([(11.0, 14.2), (11.5, 14.2)], color=AZUL, lw=GRUESO, flecha='->')
    h.caja(11.5, 13.6, 14.2, 14.8, 'Delay_Ms(1000)', tam=10)
    h.valor(12.85, 13.25, 'dura ≈ 1,00483 s reales', ha='center', tam=8)
    h.nota(0.7, 12.5, 'Delay_Ms calcula los 12 000 000 tics con SystemCoreClock = 96 MHz (nominal) ' + r('sdk') + ',\n'
           'pero el SysTick avanza con el HSI real: si el HSI va lento, el "segundo" dura más.', tam=8.5)
    # dominio del cristal
    h.dominio(15.4, 9.4, 29.6, 16.4, 'dominio del cristal (la regla)', color=MORADO)
    for (x, t, v) in [(15.9, 'HSE · Y1', '8 MHz'), (18.7, '÷ 512', 'RTCSEL = 11'), (21.5, 'RTC_CNT', '15 625 tics/s')]:
        h.caja(x, 13.6, x + 2.2, 14.8, t, usado=True, tam=10.5)
        h.valor(x + 1.1, 13.25, v, ha='center', tam=8)
        if x > 16:
            h.linea([(x - 0.6, 14.2), (x, 14.2)], color=AZUL, lw=GRUESO, flecha='->')
    h.nota(15.9, 12.5, 'El cristal es ~1000 veces más preciso que el HSI ' + r('ds_elec') + '.\n'
           'Control (sistema en HSE): 15 625 tics exactos ' + r('med_rtc') + '.', tam=8.5)
    # CPU en el medio
    h.caja(1.6, 9.9, 13.8, 11.6, 'CPU:  t0 = RTC_CNT  →  Delay_Ms(1000)  →  t1 = RTC_CNT',
           'tics = t1 − t0 ≈ 15 700        f_HSI = 8 MHz × 15 625 / tics', tam=10.5, usado=True)
    h.linea([(12.85, 13.6), (12.85, 11.6)], color=AZUL, flecha='->')
    h.linea([(22.6, 13.6), (22.6, 10.75), (13.8, 10.75)], color=MORADO, flecha='->')
    h.texto(18.5, 10.87, 'la CPU lee el contador del RTC', tam=8.5, color=MORADO, va='bottom')
    # formas de onda
    onda = {'signal': [
        {'name': 'RTCCLK (cristal)', 'wave': 'p.................'},
        {'name': 'Delay_Ms(1000)', 'wave': '0.1............0..', 'node': '..A............B'},
        {'name': 'lecturas de RTC_CNT', 'wave': 'x.=x...........=x.', 'data': ['t0', 't1']},
    ], 'edge': ['A<->B ≈ 1,00483 s según el cristal = 15 700 tics']}
    td = logic.TimingDiagram(onda, yheight=0.55, ygap=0.3, risetime=0.08, fontsize=10,
                             datafontsize=9, edgecolor=VERDE, grid=False, namecolor=NEGRO)
    h.extras.append(td.at((4.0, 8.2)))
    h.nota(0.3, 4.6, 'No está a escala: en 1 s real hay 15 625 tics del RTC.', tam=8.5)
    # resultados
    h.rect(0.3, 0.3, 29.6, 3.9, color=GRIS, fill='#fafafa', lw=1.0)
    h.texto(0.6, 3.6, 'Resultados en la placa (2026-10-04)', tam=10.5, ha='left', va='top')
    h.ref(8.3, 3.62, 'med_rtc', 'med_hsi', ha='left', va='top')
    filas = [
        ('2b · sistema en HSI', '15 698 – 15 704 tics', 'f_HSI ≈ 7 961 560 Hz · −0,48 % (promedio de 16)'),
        ('2c · control, sistema en HSE', '15 625 tics exactos (10 de 10)', 'el método no agrega error: < 1 tic (64 µs)'),
        ('RelojHSI, 2026-10-02', 'ventanas de TIM1 contra el RTC', '−0,55 %: ~700 ppm de diferencia, sin explicar todavía'),
    ]
    for i, (a, b, c) in enumerate(filas):
        yy = 2.75 - i * 0.75
        h.texto(0.6, yy, a, tam=9.5, ha='left')
        h.texto(9.0, yy, b, tam=9.5, ha='left')
        h.texto(17.4, yy, c, tam=9.5, ha='left')
    return h.guardar()


# ---------------------------------------------------------------------------
# Documento: HTML con las laminas y las tablas, impreso a PDF con Chromium
# ---------------------------------------------------------------------------
ENLACES = {
    'R14': 'https://www.wch-ic.com/downloads/CH32FV2x_V3xRM_PDF.html',
    'R15': 'https://wmsc.lcsc.com/wmsc/upload/file/pdf/v2/lcsc/2403141433_WCH-Jiangsu-Qin-Heng-CH32V203G6U6_C5142280.pdf',
    'R12': 'https://www.olimex.com/Products/RISC-V/WCH/WCH-LinkE/resources/WCH-LinkUserManual.PDF',
}
ESTADO = {'F': ('fabricante', 'f'), 'M': ('medido', 'm'), 'I': ('interpretación', 'i')}

LAMINAS_DOC = [
    ('L1_montaje', 'El montaje completo',
     '¿Qué está conectado a qué?',
     'El PC, el WCH-LinkE y la placa. El CH32V203K8T6 es una caja negra: solo se dibujan los pines '
     'que usa el proyecto, con el número del pin del LQFP32 afuera y su nombre adentro. Morado: datos '
     '(SWD y UART); rojo: alimentación; gris punteado: lo que existe pero no se usa.'),
    ('L2_arquitectura', 'Arquitectura interna del K8T6',
     '¿Cómo está organizado el chip por dentro?',
     'Núcleo, memorias, bus HB y los dos buses de periféricos (PB2 y PB1). Solo aparecen los bloques '
     'que existen en el K8T6, según la columna K8 de la tabla 2-1 del datasheet; lo que tiene el CH32V203 '
     'pero no este encapsulado está en el recuadro gris.'),
    ('L3_arbol_fuentes', 'Árbol de relojes 1/2: fuentes, PLL y selector',
     '¿De dónde sale cada reloj y qué bit lo controla?',
     'Los osciladores son cajas negras con sus bits de encendido (naranja, entran) y de "listo" (verde, '
     'salen). Cada multiplexor muestra el campo que lo controla y su valor en el paso 2. El trazo grueso '
     'es el camino activo: HSI → PLL ×12 → SYSCLK, y HSE ÷ 512 → RTC.'),
    ('L4_arbol_distribucion', 'Árbol de relojes 2/2: distribución',
     '¿Cómo llega el reloj a cada periférico?',
     'SYSCLK pasa por HPRE (HCLK) y se reparte al núcleo, al SysTick y a los dos buses. Cada periférico '
     'recibe reloj solo si su bit de habilitación vale 1 (compuerta AND). Los timers reciben el doble del '
     'reloj del bus cuando su prescaler no es ÷1.'),
    ('L5_registros', 'Registros de control, bit a bit',
     '¿Dónde está cada control dentro de los registros?',
     'RCC_CTLR, RCC_CFGR0 y RCC_BDCTLR con los valores leídos en la placa. En rojo, los bits que cambian '
     'respecto de la primera fila: pasar del cristal (1a) al HSI (1b) cambia solo HSEON, HSERDY, PLLSRC y '
     'HSIPRE.'),
    ('L6_secuencia', 'Secuencia de arranque como formas de onda',
     '¿En qué orden se encienden las cosas?',
     'La traza del proyecto v1c, dibujada en formato WaveDrom, como en la simulación de un HDL. Cada columna '
     'es un paso de SetSysClockTo96_HSI(), no un tiempo a escala. La flecha marca la espera de PLLRDY.'),
    ('L7_respaldo_rtc', 'Dominio de respaldo y RTC',
     '¿Por qué el RTC necesita tantos pasos para encenderse?',
     'El RTC vive en el dominio de respaldo, que no se borra con el reset y está protegido contra escritura '
     '(DBP). Los números en morado son los 8 pasos de rtc_init() del paso 2, ubicados donde actúan.'),
    ('L8_medicion', 'El montaje de medición del paso 2',
     '¿Cómo se mide el HSI con el cristal como regla?',
     'Dos dominios de reloj: todo lo que depende del HSI (incluido Delay_Ms) hereda su error, y el RTC '
     'cuenta el cristal. La CPU, que corre con el HSI, lee el RTC antes y después del retardo.'),
]

NO_APLICA = [
    ('LSE (32,768 kHz) y sus pines OSC32_IN/OSC32_OUT, VBAT, PC13–PC15 y TAMPER-RTC', 'ds_pinout'),
    ('USBHD/USBFS (host), TIM5 de 32 bits, USART3, UART4, SPI2, I2C2 y Ethernet', 'ds_recursos'),
    ('PLL2 y PLL3 (RCC_CTLR[29:26]) y los códigos 1000–1011 de MCO: solo modelos D8C', 'rm_ctlr'),
    ('Tabla de PLLMUL con ×6,5 (0000 = ×18): solo modelos D8C; el D6 usa 0000 = ×2 … 1111 = ×18', 'rm_cfgr0'),
    ('USBPRE = 11 (÷5, PLL a 240 MHz): solo D8 y D8W', 'rm_cfgr0'),
    ('ADC_DUTY_SEL (RCC_CFGR0[30]): solo CH32F20x_D8', 'rm_cfgr0'),
    ('I2S2, I2S3 y TRNG: aparecen en la Fig. 3-3 del manual (común a varios chips), pero no en la Fig. 2-3 del datasheet del CH32V203', 'ds_arbol'),
]

POR_CONFIRMAR = [
    ('Mecanismo de caja negra: el circuito interno de cada bloque no se publica; se dibujan solo entradas, salidas y bits de control.', 'i_caja'),
    ('El cristal Y1 es de 8 MHz: deducido (HSE_VALUE, UART legible, control 2c); la marca de Y1 no se leyó.', 'i_y1'),
    ('Sin pin VBAT en el LQFP32: se asume que el dominio de respaldo queda unido a VDD por dentro.', 'i_vbat'),
    ('RCC_CFGR0[31:28] (ADCDUTY y otros) se marcaron "ver RM": no se revisó bit a bit si aplican al D6.', 'rm_cfgr0'),
    ('RCC_CTLR bit 2 y bits 20–23 se dibujan como reservados porque el manual no les asigna función.', 'rm_ctlr'),
    ('La Fig. 6-1 del manual llama RTC_PRL al registro de recarga del prescaler; en la descripción de registros se llama RTC_PSCRH/RTC_PSCRL.', 'rm_rtc'),
    ('Diferencia de ~700 ppm entre RelojHSI (−0,55 %) y los pasos 2 a 6 (−0,48 %): no viene del método (paso 3) ni de la salida MCO (paso 6c); es un corrimiento global del HSI entre días (paso 4), quizás por temperatura o alimentación, sin comprobar.', 'med_rtc'),
]


def esc(t):
    return html.escape(t)


def construir_html(laminas):
    """laminas: dict nombre -> ruta del SVG."""
    css = """
    @page { size: A4 landscape; margin: 9mm 11mm 9mm 11mm; }
    * { box-sizing: border-box; }
    html, body { margin: 0; padding: 0; background: #ffffff; color: #1d1d1f;
      font-family: 'Liberation Sans', Arial, Helvetica, sans-serif; font-size: 9.2pt; }
    .pagina { height: 191mm; display: flex; flex-direction: column; page-break-after: always;
      break-after: page; overflow: hidden; }
    .pagina:last-child { page-break-after: auto; break-after: auto; }
    .cabecera { display: flex; justify-content: space-between; align-items: baseline;
      border-bottom: 1.5px solid #1f5fbf; padding-bottom: 1.6mm; margin-bottom: 2.4mm; }
    .cabecera .num { color: #1f5fbf; font-weight: bold; font-size: 10pt; letter-spacing: .04em; }
    .cabecera h2 { font-size: 14pt; margin: 0 0 0 3mm; flex: 1; font-weight: 600; }
    .cabecera .chip { color: #6b6b6b; font-size: 8.5pt; }
    .lectura { display: flex; gap: 6mm; margin-bottom: 2.4mm; font-size: 9pt; line-height: 1.35; }
    .lectura .pregunta { color: #1f5fbf; font-weight: 600; min-width: 62mm; }
    .figura { flex: 1; display: flex; align-items: center; justify-content: center; min-height: 0; }
    .figura img { max-width: 100%; max-height: 100%; object-fit: contain; }
    .pie { display: flex; justify-content: space-between; color: #8a8a8a; font-size: 7.5pt;
      border-top: 0.8px solid #d9d9d9; padding-top: 1.2mm; margin-top: 1.5mm; }
    h1 { font-size: 26pt; margin: 0 0 2mm 0; font-weight: 600; letter-spacing: -.01em; }
    h3 { font-size: 11pt; margin: 3mm 0 1.5mm 0; color: #1f5fbf; }
    p { margin: 0 0 2mm 0; line-height: 1.4; max-width: 175mm; }
    table { border-collapse: collapse; width: 100%; font-size: 8pt; }
    th { text-align: left; background: #eef3fb; color: #1d1d1f; font-weight: 600;
      padding: 1.1mm 1.5mm; border-bottom: 1px solid #b9c9e6; }
    td { padding: 0.9mm 1.5mm; border-bottom: 0.6px solid #e3e3e3; vertical-align: top; }
    td.n { color: #1f5fbf; font-weight: bold; width: 7mm; text-align: right; }
    .est { display: inline-block; padding: 0.2mm 1.4mm; border-radius: 1mm; font-size: 7.2pt; }
    .est.f { background: #e7effb; color: #1f5fbf; }
    .est.m { background: #e3f2e4; color: #2e7d32; }
    .est.i { background: #fbe3cc; color: #9a4a00; }
    a { color: #1f5fbf; text-decoration: none; }
    .portada { justify-content: flex-start; }
    .portada .sub { font-size: 12.5pt; color: #4a4a4a; margin-bottom: 4mm; }
    .meta { display: grid; grid-template-columns: 34mm 1fr; gap: 0.6mm 3mm; font-size: 9pt;
      margin-bottom: 3mm; max-width: 175mm; }
    .meta div:nth-child(odd) { color: #6b6b6b; }
    .dos { display: flex; gap: 8mm; }
    .dos > div { flex: 1; min-width: 0; }
    ul { margin: 0 0 2mm 0; padding-left: 5mm; line-height: 1.4; }
    li { margin-bottom: 0.8mm; }
    code { font-family: 'Liberation Mono', 'Courier New', monospace; font-size: 8.2pt; background: #f3f3f3;
      padding: 0 1mm; border-radius: 0.8mm; }
    .ref { color: #7a7a7a; }
    """
    total = 1 + len(LAMINAS_DOC) + 2 + 1   # portada, laminas, 2 de referencias, notas
    partes = [f'<!doctype html><html lang="es"><head><meta charset="utf-8">'
              f'<title>CH32V203K8T6 · Esquema lógico</title><style>{css}</style></head><body>']

    def pie(n):
        return (f'<div class="pie"><span>CH32V203K8T6 · esquema lógico · v{VERSION} · {FECHA}</span>'
                f'<span>generado con Claude Code · schemdraw {schemdraw.__version__}</span>'
                f'<span>página {n} de {total}</span></div>')

    def cab(num, titulo):
        return (f'<div class="cabecera"><span class="num">{esc(num)}</span><h2>{esc(titulo)}</h2>'
                f'<span class="chip">CH32V203K8T6 · CH32V20x_D6 · LQFP32</span></div>')

    rel = lambda ruta: os.path.relpath(ruta, AQUI).replace(os.sep, '/')

    # --- portada -----------------------------------------------------------------
    filas_indice = ''.join(
        f'<tr><td class="n">{i}</td><td>{esc(t)}</td><td>{esc(q)}</td><td>{i + 1}</td></tr>'
        for i, (_n, t, q, _d) in enumerate(LAMINAS_DOC, start=1))
    partes.append(
        '<div class="pagina portada">' + cab('', 'Proyecto computador neuromórfico') +
        '<h1>CH32V203K8T6 · Esquema lógico</h1>'
        '<div class="sub">Relojes, registros de control y montaje de medición, dibujados como cajas negras</div>'
        '<div class="dos"><div>'
        '<div class="meta">'
        '<div>Chip</div><div>CH32V203K8T6 (familia CH32V20x_D6, LQFP32, RISC-V QingKe V4B)</div>'
        '<div>Placa</div><div>CH32V203K-R0-1v0 (EVT de WCH) con WCH-LinkE R0-1v3</div>'
        '<div>Configuración</div><div>la del paso 2 (<code>CLK_projects/CLK_CH32V203K8T_v2</code>); los registros muestran también 1a y 1b</div>'
        f'<div>Versión</div><div>{VERSION} · {FECHA}</div>'
        f'<div>Herramientas</div><div>schemdraw {schemdraw.__version__} (MIT, github.com/cdelker/schemdraw) y Chromium para el PDF</div>'
        '<div>Fuente</div><div><code>docs/esquema_logico/fuente/generar_esquema.py</code></div>'
        '<div>Generado con</div><div><b>Claude</b>: lo hizo Claude Code (modelo Claude Opus 5.5, de Anthropic) '
        'a pedido del usuario. Los datos se verificaron en las fuentes citadas; conviene contrastarlos con '
        'la tabla de referencias.</div>'
        '</div>'
        '<p>Este documento junta en dibujos lo que la documentación del repo tenía repartido en tablas y '
        'diagramas de texto. Cada bloque se dibuja como <b>caja negra</b>: solo sus entradas, sus salidas '
        'y los bits de registro que lo controlan, porque WCH no publica el circuito interno. Cada bloque y '
        'cada nombre lleva un número entre corchetes que apunta a la <b>tabla de referencias</b> del final, '
        'con la página exacta de donde salió. Solo se incluye lo que existe en el CH32V203K8T6.</p>'
        '</div><div>'
        '<h3>Láminas</h3><table><tr><th></th><th>Lámina</th><th>Pregunta que responde</th><th>Pág.</th></tr>'
        + filas_indice + '</table>'
        '<h3>Estado de cada dato</h3>'
        '<p><span class="est f">fabricante</span> tomado del manual, del datasheet o del código de WCH · '
        '<span class="est m">medido</span> leído en la placa del proyecto · '
        '<span class="est i">interpretación</span> deducción propia, no documentada por WCH.</p>'
        '</div></div>'
        '<h3>Convenciones de los dibujos</h3>'
        f'<div class="figura"><img src="{rel(laminas["L0_convenciones"])}" alt="Convenciones"></div>'
        + pie(1) + '</div>')

    # --- laminas -----------------------------------------------------------------
    for i, (nombre, titulo, pregunta, lectura) in enumerate(LAMINAS_DOC, start=1):
        partes.append(
            '<div class="pagina">' + cab(f'LÁMINA {i}', titulo) +
            f'<div class="lectura"><div class="pregunta">{esc(pregunta)}</div><div>{esc(lectura)}</div></div>'
            f'<div class="figura"><img src="{rel(laminas[nombre])}" alt="{esc(titulo)}"></div>'
            + pie(i + 1) + '</div>')

    # --- referencias -------------------------------------------------------------
    def enlace(fuente):
        for k, url in ENLACES.items():
            if f'[{k}' in fuente:
                return f'<a href="{url}">{esc(fuente)}</a>'
        return esc(fuente)

    filas = []
    for i, (clave, fuente, que, donde, est) in enumerate(REFS, start=1):
        nombre_est, clase = ESTADO[est]
        filas.append(f'<tr><td class="n">[{i}]</td><td>{enlace(fuente)}</td><td>{esc(que)}</td>'
                     f'<td>{esc(donde)}</td><td><span class="est {clase}">{nombre_est}</span></td></tr>')
    mitad = 15
    for parte, (a, b) in enumerate([(0, mitad), (mitad, len(filas))]):
        n_pag = len(LAMINAS_DOC) + 2 + parte
        partes.append(
            '<div class="pagina">' + cab('REFERENCIAS', f'De dónde salió cada bloque y cada nombre ({parte + 1}/2)') +
            '<p>Las páginas son las del visor PDF de las copias locales (L10 y L11), como en el resto del repo. '
            'Los IDs R# y L# son los de <code>docs/referencias.md</code>.</p>'
            '<table><tr><th></th><th>Fuente</th><th>Qué se tomó</th><th>Dónde</th><th>Estado</th></tr>'
            + ''.join(filas[a:b]) + '</table>' + pie(n_pag) + '</div>')

    # --- lo que no aplica y lo que falta confirmar --------------------------------
    li_no = ''.join(f'<li>{esc(t)} <span class="ref">{r(c)}</span></li>' for t, c in NO_APLICA)
    li_pc = ''.join(f'<li>{esc(t)} <span class="ref">{r(c)}</span></li>' for t, c in POR_CONFIRMAR)
    partes.append(
        '<div class="pagina">' + cab('NOTAS', 'Qué quedó fuera, qué falta confirmar y cómo regenerar') +
        '<div class="dos"><div>'
        '<h3>Del manual y del datasheet, pero no del K8T6</h3>'
        '<p>El manual de referencia cubre toda la familia (CH32F20x, V20x, V30x y V31x). Esto aparece en '
        'él pero no se dibuja, porque no existe o no aplica en el CH32V203K8T6:</p>'
        f'<ul>{li_no}</ul>'
        '<h3>Interpretaciones y datos por confirmar</h3>'
        f'<ul>{li_pc}</ul>'
        '</div><div>'
        '<h3>Cómo regenerar este PDF</h3>'
        '<p>Las láminas son SVG generados por código; para corregir o agregar algo, se edita '
        '<code>fuente/generar_esquema.py</code> y se vuelve a correr. Detalle en '
        '<code>docs/esquema_logico/README.md</code>.</p>'
        '<p><b>Omarchy / Arch</b> (verificado): '
        '<code>python3 -m venv ~/.venvs/esquema</code>, '
        '<code>~/.venvs/esquema/bin/pip install schemdraw</code> y '
        '<code>~/.venvs/esquema/bin/python docs/esquema_logico/fuente/generar_esquema.py</code>. '
        'Alternativa sin venv: <code>sudo pacman -S python-schemdraw</code> (repo extra).</p>'
        '<p><b>Windows</b> (sin verificar): <code>py -m pip install schemdraw</code> y '
        '<code>py docs\\esquema_logico\\fuente\\generar_esquema.py</code>, con Chrome o Edge instalados '
        '(o la variable <code>CHROME</code> con la ruta del ejecutable).</p>'
        '<h3>Qué se usó para dibujar</h3>'
        '<ul><li>schemdraw: elementos, multiplexores y compuertas armados con sus primitivas de dibujo; '
        '<code>logic.TimingDiagram</code> para las formas de onda (formato WaveJSON de WaveDrom).</li>'
        '<li>Chromium en modo sin ventana (<code>--headless --print-to-pdf</code>) para pasar el HTML a PDF.</li>'
        '<li>Los datos se verificaron leyendo las páginas citadas de las copias locales del manual y del '
        'datasheet, y los archivos del SDK; las mediciones salen de la bitácora.</li></ul>'
        '</div></div>' + pie(total) + '</div>')
    partes.append('</body></html>')
    with open(HTML, 'w', encoding='utf-8') as f:
        f.write(''.join(partes))
    return HTML


def buscar_chromium():
    cand = [os.environ.get('CHROME')] + [shutil.which(n) for n in (
        'chromium', 'chromium-browser', 'google-chrome', 'google-chrome-stable', 'chrome', 'msedge')]
    cand += [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
             r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
    for c in cand:
        if c and os.path.exists(c):
            return c
    return None


def imprimir_pdf(ruta_html):
    navegador = buscar_chromium()
    if not navegador:
        print('No se encontró Chromium, Chrome ni Edge: defina la variable CHROME.', file=sys.stderr)
        return None
    url = 'file://' + ('/' if os.name == 'nt' else '') + os.path.abspath(ruta_html).replace(os.sep, '/')
    subprocess.run([navegador, '--headless', '--disable-gpu', '--no-sandbox',
                    '--no-pdf-header-footer', f'--print-to-pdf={PDF}', url],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return PDF


def main():
    funciones = [lamina_convenciones, lamina_montaje, lamina_arquitectura, lamina_arbol_fuentes,
                 lamina_arbol_distribucion, lamina_registros, lamina_secuencia, lamina_rtc,
                 lamina_medicion]
    laminas = {}
    for f in funciones:
        ruta = f()
        laminas[os.path.splitext(os.path.basename(ruta))[0]] = ruta
        print('lámina:', os.path.relpath(ruta, BASE))
    ruta_html = construir_html(laminas)
    print('html:  ', os.path.relpath(ruta_html, BASE))
    pdf = imprimir_pdf(ruta_html)
    if pdf:
        print('pdf:   ', os.path.relpath(pdf, BASE))


if __name__ == '__main__':
    main()
