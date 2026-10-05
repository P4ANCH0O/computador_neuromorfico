#!/usr/bin/env python3
"""Arma el glosario de siglas del proyecto (CH32V203K8T6) en PDF.

Salida: firmware/manual/NEU_projects/Glosario_siglas_CH32V203K8T6.pdf

Cada sigla lleva: de dónde viene (en inglés), qué significa, dónde está (registro y
bits, o pin) y la fuente. Las descripciones de los campos de registro salen del
manual de referencia [R14, L10]; las páginas son las del visor PDF.

Requisitos: pypdf y reportlab (en ~/.venvs/esquema), Chromium y Liberation Sans.
Uso, desde la raíz del repo:
    ~/.venvs/esquema/bin/python firmware/claude/NEU_projects/glosario/generar_glosario.py
"""
import html
import io
import os
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

REPO = Path(__file__).resolve().parents[4]
SALIDA = REPO / 'firmware/manual/NEU_projects/Glosario_siglas_CH32V203K8T6.pdf'
FECHA = '2026-10-05'

# (sigla, viene de, qué significa, dónde, fuente, tema)
# Fuente: RM = manual de referencia V2.5, DS = datasheet V2.8 (páginas del visor);
# "rec. N" = página del recopilatorio de relojes. En "viene de", el texto entre
# comillas es la descripción literal del RM.
SIGLAS = [
    # --- Relojes ---
    ('HSI', 'High-Speed Internal', 'Oscilador RC interno de 8 MHz, calibrado de fábrica. El chip siempre arranca con él. El tuyo va a −0,48 %.', 'Dentro del chip', 'RM 33, 35–36 · DS 47 · rec. 8–9', 'Reloj'),
    ('HSE', 'High-Speed External', 'Oscilador de alta velocidad con cristal externo, o con un reloj externo en modo bypass. En tu placa: cristal Y1 de 8 MHz.', 'OSC_IN / OSC_OUT (pines 2 y 3)', 'RM 36 · DS 46 · rec. 3, 9', 'Reloj'),
    ('LSI', 'Low-Speed Internal', 'Oscilador RC interno lento, de ~40 kHz (de 25 a 60 kHz). El tuyo midió ~37 kHz. Alimenta al IWDG y puede alimentar al RTC.', 'Dentro del chip', 'RM 37 · DS 47 · rec. 10', 'Reloj'),
    ('LSE', 'Low-Speed External', 'Oscilador para un cristal de 32,768 kHz. <b>No existe en el K8T6</b>: el LQFP32 no tiene sus pines, y la placa no trae el cristal.', 'OSC32_IN / OSC32_OUT (no están en tu chip)', 'RM 37 · DS 23 · rec. 6, 10', 'Reloj'),
    ('PLL', 'Phase-Locked Loop (lazo de enganche de fase)', 'Multiplica la frecuencia de entrada. En tu chip: 8 MHz × 12 = 96 MHz. No es un oscilador: necesita una fuente (HSI o HSE).', 'RCC_CTLR, RCC_CFGR0, EXTEN_CTR', 'RM 37 · rec. 10', 'Reloj'),
    ('PLLCLK', 'PLL clock', 'La salida del PLL.', '—', 'RM 33', 'Reloj'),
    ('RC', 'Resistor–Capacitor', 'Oscilador hecho con resistencias y condensadores dentro del chip: barato y rápido de arrancar, pero impreciso (HSI, LSI).', '—', 'RM 33', 'Reloj'),
    ('XT', 'Crystal (cristal)', 'Abreviatura de cristal en nombres de bits, como PLLXTPRE.', '—', 'RM 44', 'Reloj'),
    ('SYSCLK', 'System Clock', 'El reloj del sistema. Lo elige SW entre HSI, HSE y PLL. El tuyo: 96 MHz desde el PLL.', 'RCC_CFGR0.SW', 'RM 38 · rec. 11', 'Reloj'),
    ('HCLK', 'HB clock (el AHB clock de ARM)', 'Reloj del bus HB: núcleo, memoria y DMA. HCLK = SYSCLK / HPRE.', '—', 'RM 38', 'Reloj'),
    ('PCLK1', 'PB1 clock (el APB1 de ARM)', 'Reloj del bus PB1. PCLK1 = HCLK / PPRE1. El tuyo: 48 MHz.', '—', 'RM 38', 'Reloj'),
    ('PCLK2', 'PB2 clock (el APB2 de ARM)', 'Reloj del bus PB2. PCLK2 = HCLK / PPRE2. El tuyo: 96 MHz.', '—', 'RM 38', 'Reloj'),
    ('TIMxCLK', 'Timer x clock', 'Reloj de los timers: igual a PCLK si el divisor de su bus es ÷1, y el doble si no lo es. El tuyo (TIM2/TIM3): 48 MHz × 2 = 96 MHz.', '—', 'RM 33', 'Reloj'),
    ('ADCCLK', 'ADC clock', 'Reloj del ADC = PCLK2 / ADCPRE. No debe pasar de 14 MHz.', '—', 'RM 45', 'Reloj'),
    ('RTCCLK', 'RTC clock', 'Reloj del RTC, elegido por RTCSEL: LSE, LSI o HSE dividido (÷512 en tu chip = 15 625 Hz).', 'RCC_BDCTLR.RTCSEL', 'RM 38', 'Reloj'),
    ('CK_INT', 'Internal clock (del timer)', 'Reloj interno que entra al prescaler de un timer cuando SMS = 000.', '—', 'RM 247', 'Timer'),
    ('MCO', 'Microcontroller Clock Output', 'Saca un reloj interno por PA8 para medirlo o compartirlo: 0100 = SYSCLK, 0101 = HSI, 0110 = HSE, 0111 = PLL/2.', 'RCC_CFGR0 [27:24]', 'RM 39, 43 · rec. 12, 22', 'Reloj'),
    ('CSS', 'Clock Security System', 'Vigila el HSE: si falla, el sistema pasa al HSI y se genera una interrupción.', 'RCC_CTLR.CSSON', 'RM 39', 'Reloj'),
    ('OSC_IN / OSC_OUT', 'Oscillator input / output', 'Pines del cristal del HSE (2 y 3 del LQFP32). Sin cristal se pueden usar como PD0/PD1.', 'Pines 2 y 3', 'DS 23 · rec. 6', 'Placa'),
    ('OSC32_IN / OSC32_OUT', 'Oscillator 32 kHz input / output', 'Pines del cristal del LSE (PC14/PC15). No existen en el LQFP32.', '—', 'DS 23', 'Placa'),
    ('HB', 'Nombre de WCH para el AHB de ARM', 'Bus rápido que une el núcleo, las memorias, el DMA y el puente hacia los buses PB. El RM llama "HB Peripheral Clock Enable Register" a RCC_AHBPCENR.', '—', 'RM 40, 51', 'Reloj'),
    ('PB1 / PB2', 'Nombres de WCH para APB1 / APB2 de ARM', 'Buses de periféricos. En PB2 están GPIO, AFIO, USART1 y TIM1; en PB1, TIM2 a TIM4, entre otros.', 'RCC_APB1PCENR / RCC_APB2PCENR', 'RM 33, 53–55', 'Reloj'),
    ('AHB / APB', 'Advanced High-performance Bus / Advanced Peripheral Bus (ARM)', 'Los nombres de ARM que WCH abrevia como HB y PB1/PB2. Aparecen en los nombres de registros (RCC_APB2PCENR) y de funciones del SDK.', '—', 'RM 40', 'Reloj'),
    ('ppm', 'Partes por millón', '1 ppm = 0,0001 %. En 8 MHz, 1 ppm son 8 Hz.', '—', 'Proyecto', 'Unidad'),

    # --- RCC ---
    ('RCC', 'Reset and Clock Control', 'Bloque que maneja los resets y los relojes del chip.', 'Base 0x40021000', 'RM 30', 'RCC'),
    ('RCC_CTLR', 'Clock Control Register', 'Encendido y "listo" del HSI, el HSE y el PLL, y la calibración del HSI. El tuyo: 0x03006E83.', '0x40021000', 'RM 41–42 · rec. 20–21', 'RCC'),
    ('RCC_CFGR0', 'Clock Configuration Register 0', 'Selectores (SW, PLLSRC, MCO), multiplicador (PLLMUL) y divisores (HPRE, PPRE1/2, ADCPRE, USBPRE). El tuyo: 0x0028040A.', '0x40021004', 'RM 43–46 · rec. 22–25', 'RCC'),
    ('RCC_INTR', 'Clock Interrupt Register', 'Interrupciones de "listo" de cada oscilador y de falla del CSS.', '0x40021008', 'RM 46', 'RCC'),
    ('RCC_AHBPCENR', 'HB Peripheral Clock Enable Register', 'Habilita el reloj de los periféricos del bus HB.', '0x40021014', 'RM 51', 'RCC'),
    ('RCC_APB2PCENR', 'PB2 Peripheral Clock Enable Register', 'Habilita el reloj de cada periférico de PB2 (IOPAEN, AFIOEN, TIM1EN, USART1EN…).', '0x40021018', 'RM 53', 'RCC'),
    ('RCC_APB1PCENR', 'PB1 Peripheral Clock Enable Register', 'Habilita el reloj de cada periférico de PB1 (TIM2EN, TIM3EN…).', '0x4002101C', 'RM 54–55', 'RCC'),
    ('RCC_BDCTLR', 'Backup Domain Control Register', 'LSE, selector del reloj del RTC (RTCSEL), RTCEN y reset del dominio de respaldo (BDRST).', '0x40021020', 'RM 55–56 · rec. 26–27', 'RCC'),
    ('RCC_RSTSCKR', 'Control/Status Register (así lo llama el RM)', 'Encendido y "listo" del LSI, y las banderas que dicen qué causó el último reset.', '0x40021024', 'RM 56–57 · rec. 28', 'RCC'),
    ('HSION', 'HSI on', '"HSI clock (8MHz) enable control bit". Enciende el HSI.', 'RCC_CTLR [0]', 'RM 42', 'RCC'),
    ('HSIRDY', 'HSI ready', '"HSI clock (8MHz) ready flag bit (Set by hardware)". El hardware avisa que el HSI está estable.', 'RCC_CTLR [1]', 'RM 42', 'RCC'),
    ('HSITRIM', 'HSI trimming (ajuste fino)', '"HSI clock trimming": valor que se suma a HSICAL para ajustar el HSI. 16 por defecto; en tu chip, cada paso son ~17,8 kHz (CLK, paso 4).', 'RCC_CTLR [7:3]', 'RM 41–42', 'RCC'),
    ('HSICAL', 'HSI calibration', '"HSI clock calibration, automatically initialized at startup". Valor de fábrica, solo lectura. El tuyo: 110 (0x6E).', 'RCC_CTLR [15:8]', 'RM 41–42', 'RCC'),
    ('HSEON', 'HSE on', '"HSE clock enable control bit". Enciende el oscilador del cristal.', 'RCC_CTLR [16]', 'RM 42', 'RCC'),
    ('HSERDY', 'HSE ready', '"HSE clock ready flag bit (Set by hardware)".', 'RCC_CTLR [17]', 'RM 42', 'RCC'),
    ('HSEBYP', 'HSE bypass', '"HSE clock bypass control bit": usar un reloj externo ya hecho en vez del cristal. Solo se escribe con HSEON = 0.', 'RCC_CTLR [18]', 'RM 42', 'RCC'),
    ('CSSON', 'CSS on', '"Clock security system enable control bit".', 'RCC_CTLR [19]', 'RM 41', 'RCC'),
    ('PLLON', 'PLL on', '"PLL clock enable control bit".', 'RCC_CTLR [24]', 'RM 41', 'RCC'),
    ('PLLRDY', 'PLL ready', '"PLL clock ready lock flag bit": 1 = el PLL está enganchado (locked).', 'RCC_CTLR [25]', 'RM 41', 'RCC'),
    ('SW', 'System clock switch', '"System clock source switch": 00 = HSI, 01 = HSE, 10 = PLL. Lo escribe el software.', 'RCC_CFGR0 [1:0]', 'RM 46 · rec. 25', 'RCC'),
    ('SWS', 'System clock switch status', '"System clock (SYSCLK) switch status (set by hardware)": confirma qué reloj está usando el sistema. Mismos códigos que SW.', 'RCC_CFGR0 [3:2]', 'RM 46 · rec. 25', 'RCC'),
    ('HPRE', 'HB prescaler', '"HB clock source prescaler control": SYSCLK → HCLK, de ÷1 a ÷512. El tuyo: ÷1.', 'RCC_CFGR0 [7:4]', 'RM 46', 'RCC'),
    ('PPRE1', 'PB1 prescaler', '"PB1 clock source prescaler control": HCLK → PCLK1, de ÷1 a ÷16. El tuyo: ÷2.', 'RCC_CFGR0 [10:8]', 'RM 45', 'RCC'),
    ('PPRE2', 'PB2 prescaler', '"PB2 clock source prescaler control": HCLK → PCLK2, de ÷1 a ÷16. El tuyo: ÷1.', 'RCC_CFGR0 [13:11]', 'RM 45', 'RCC'),
    ('ADCPRE', 'ADC prescaler', '"ADC clock source prescaler control": PCLK2 ÷2, ÷4, ÷6 o ÷8.', 'RCC_CFGR0 [15:14]', 'RM 45', 'RCC'),
    ('PLLSRC', 'PLL source', 'Fuente del PLL: 0 = HSI (entero o ÷2, según HSIPRE), 1 = HSE (entero o ÷2, según PLLXTPRE). El tuyo: 0.', 'RCC_CFGR0 [16]', 'RM 45 · rec. 24', 'RCC'),
    ('PLLXTPRE', 'PLL crystal prescaler', '"HSE divider for PLL entry": el HSE entra al PLL entero o ÷2. Solo se escribe con el PLL apagado.', 'RCC_CFGR0 [17]', 'RM 44', 'RCC'),
    ('PLLMUL', 'PLL multiplication factor', '"PLL multiplication factor": de ×2 a ×16, y el código 1111 = ×18. 1010 = ×12 (el tuyo). Solo se escribe con el PLL apagado.', 'RCC_CFGR0 [21:18]', 'RM 44 · rec. 23', 'RCC'),
    ('USBPRE', 'USB prescaler', '"USBFS/USBOTG clock prescaler configuration": deja el reloj del USB en 48 MHz.', 'RCC_CFGR0 [23:22]', 'RM 43', 'RCC'),
    ('CSSF / CSSC', 'CSS flag / CSS clear', 'Bandera de falla del HSE detectada por el CSS, y el bit que la borra.', 'RCC_INTR', 'RM 46', 'RCC'),
    ('IOPAEN', 'IO port A enable', '"IO port PA clock enable bit". Sin él, GPIOA no funciona.', 'RCC_APB2PCENR [2]', 'RM 53', 'RCC'),
    ('AFIOEN', 'AFIO enable', '"Alternate function IO clock enable bit". Hace falta para AFIO_EXTICR (EXTI) y los remapeos.', 'RCC_APB2PCENR [0]', 'RM 53', 'RCC'),
    ('xxxEN', 'Enable', 'Habilitación del reloj de un periférico: TIM1EN, USART1EN, TIM2EN, TIM3EN…', 'RCC_APBxPCENR', 'RM 53–55', 'RCC'),
    ('LSION', 'LSI on', '"Internal low-speed clock (LSI) enable control bit".', 'RCC_RSTSCKR [0]', 'RM 57 · rec. 28', 'RCC'),
    ('LSIRDY', 'LSI ready', '"Internal low-speed clock (LSI) ready flag bit (Set by hardware)".', 'RCC_RSTSCKR [1]', 'RM 57 · rec. 28', 'RCC'),
    ('RMVF', 'Remove reset flag', '"Remove reset flag control": borra las banderas de la causa del reset.', 'RCC_RSTSCKR [24]', 'RM 57', 'RCC'),
    ('LSEON', 'LSE on', '"External low-speed crystal oscillator enable control bit". En tu chip no sirve: no hay LSE.', 'RCC_BDCTLR [0]', 'RM 56', 'RCC'),
    ('LSERDY', 'LSE ready', '"External low-speed oscillator ready flag bit".', 'RCC_BDCTLR [1]', 'RM 56', 'RCC'),
    ('LSEBYP', 'LSE bypass', '"External low-speed (LSE) oscillator bypass control bit".', 'RCC_BDCTLR [2]', 'RM 56', 'RCC'),
    ('RTCSEL', 'RTC clock source selection', '01 = LSE, 10 = LSI, 11 = HSE dividido (÷512 en tu chip). Una vez elegido, solo se cambia con un BDRST.', 'RCC_BDCTLR [9:8]', 'RM 56 · rec. 27', 'RCC'),
    ('RTCEN', 'RTC enable', '"RTC clock enable control".', 'RCC_BDCTLR [15]', 'RM 55', 'RCC'),
    ('BDRST', 'Backup domain reset', '"Backup domain software reset control": reinicia todo el dominio de respaldo.', 'RCC_BDCTLR [16]', 'RM 55', 'RCC'),
    ('EXTEN', 'Extended configuration', 'Bloque de configuración extendida de WCH (no está en el RCC).', 'Base 0x40023800', 'RM 618', 'RCC'),
    ('EXTEN_CTR', 'Configure Extended Control Register', 'Registro de configuración extendida: HSIPRE, ajustes del regulador interno (LDOTRIM), USB y otros. El tuyo: 0x00000A50.', '0x40023800', 'RM 618–619 · rec. 29–30', 'RCC'),
    ('HSIPRE', 'HSI prescaler', '"0: HSI clock divided by 2 selected as PLL input clock; 1: HSI clock selected as PLL input clock". Solo se escribe con el PLL apagado. El tuyo: 1.', 'EXTEN_CTR [4]', 'RM 619 · rec. 30', 'RCC'),

    # --- Respaldo, RTC y energía ---
    ('BKP', 'Backup registers', 'Registros que se conservan en el dominio de respaldo.', '—', 'RM 64', 'Respaldo'),
    ('RTC', 'Real-Time Clock', 'Contador de tiempo del dominio de respaldo. En el CLK lo usaste como regla para medir el HSI.', 'Base 0x40002800', 'RM 71', 'Respaldo'),
    ('RTC_CNTH / RTC_CNTL', 'RTC counter register high / low', 'Las dos mitades de 16 bits del contador de 32 bits del RTC.', '0x40002818 / 0x4000281C', 'RM 72', 'Respaldo'),
    ('RTC_PSCRH / RTC_PSCRL', 'Prescaler reload register high / low', 'Divisor del RTC. Con 0, el contador avanza en cada tic de RTCCLK.', '0x40002808 / 0x4000280C', 'RM 72', 'Respaldo'),
    ('RTC_CTLRL', 'RTC control register low', 'Contiene RSF, CNF y RTOFF.', '0x40002804', 'RM 72–74', 'Respaldo'),
    ('RSF', 'Registers synchronized flag', '"0: Register not synchronized; 1: Register synchronized". Hay que esperarla antes de leer el RTC.', 'RTC_CTLRL [3]', 'RM 73', 'Respaldo'),
    ('RTOFF', 'RTC operation off', '"0: Last write operation on RTC is still ongoing; 1: … completed". Hay que esperarla antes de escribir.', 'RTC_CTLRL [5]', 'RM 73', 'Respaldo'),
    ('CNF', '(RTC) Configuration flag · (GPIO) Configuration', 'Dos usos. En el RTC, el bit que entra al modo de configuración para escribir sus registros. En GPIO, los 2 bits que eligen el tipo de entrada o salida (ver MODE).', 'RTC_CTLRL [4] · GPIOx_CFGLR', 'RM 73 · RM 145', 'Respaldo'),
    ('PWR / PWR_CTLR', 'Power control / Power Control Register', 'Bloque y registro de control de la alimentación y los modos de bajo consumo.', '0x40007000', 'RM 22, 27', 'Respaldo'),
    ('DBP', 'El RM lo describe como "Write enable for the backup area"', 'Permite escribir en el dominio de respaldo (RTC, BKP, RCC_BDCTLR), que después de un reset está protegido contra escritura.', 'PWR_CTLR [8]', 'RM 27–28', 'Respaldo'),
    ('IWDG', 'Independent Watchdog', 'Perro guardián independiente: reinicia el chip si el programa se cuelga. Usa siempre el LSI.', '—', 'RM 39, 77', 'Respaldo'),
    ('WWDG', 'Window Watchdog', 'Perro guardián con ventana de tiempo. En el CLK 1c, el lazo por defecto donde quedó el chip tenía la etiqueta WWDG_IRQHandler.', '—', 'RM 81', 'Respaldo'),

    # --- Timers ---
    ('TIM / TIMx', 'Timer', 'Contador por hardware. TIM1 es avanzado (ADTM); TIM2 a TIM4 son de uso general (GPTM).', '—', 'RM 211, 244', 'Timer'),
    ('ADTM', 'Advanced-control Timer', 'Timer avanzado (TIM1), el del paso 3 del CLK.', '—', 'RM 211', 'Timer'),
    ('GPTM', 'General-purpose Timer', 'Timers de uso general TIM2 a TIM4, de 16 bits.', '—', 'RM 244', 'Timer'),
    ('CNT', 'Counter', '"Real-time value of timer counter".', 'TIMx_CNT (TIM3: 0x40000424)', 'RM 268', 'Timer'),
    ('PSC', 'Prescaler', 'Divide el reloj del timer: frecuencia del contador = TIMxCLK / (PSC + 1).', 'TIMx_PSC (TIM3: 0x40000428)', 'RM 269', 'Timer'),
    ('ATRLR / ARR', 'Auto-reload register', 'Hasta dónde cuenta el contador antes de volver a 0 (en el SDK, TIM_Period). El campo se llama ARR, como el registro equivalente de STM32.', 'TIMx_ATRLR (TIM3: 0x4000042C)', 'RM 269', 'Timer'),
    ('CTLR1', 'Control Register 1 (del timer)', 'Registro de control: CEN, DIR, OPM, URS y ARPE.', 'TIMx_CTLR1', 'RM 255–256', 'Timer'),
    ('CEN', 'Counter enable', '"Counter enable": arranca el contador.', 'TIMx_CTLR1 [0]', 'RM 256', 'Timer'),
    ('ARPE', 'Auto-reload preload enable', 'Si vale 1, un nuevo ATRLR recién se aplica en la próxima actualización.', 'TIMx_CTLR1 [7]', 'RM 255', 'Timer'),
    ('DMAINTENR', 'DMA/Interrupt Enable Register', 'Habilita las interrupciones y los pedidos de DMA del timer.', 'TIMx_DMAINTENR', 'RM 260–261', 'Timer'),
    ('UIE', 'Update interrupt enable', '"Update interrupt enable": interrupción cada vez que el contador se recarga.', 'TIMx_DMAINTENR [0]', 'RM 261', 'Timer'),
    ('CC1IE', 'Compare/capture 1 interrupt enable', '"Interrupt enable of compare/capture1".', 'TIMx_DMAINTENR [1]', 'RM 261', 'Timer'),
    ('INTFR', 'Interrupt Flag Register', 'Banderas de interrupción. Existe en los timers (TIMx_INTFR) y en EXTI (EXTI_INTFR).', 'TIMx_INTFR · EXTI_INTFR', 'RM 261, 103', 'Timer'),
    ('UIF', 'Update interrupt flag', '"Set by hardware and cleared by software" en cada evento de actualización.', 'TIMx_INTFR [0]', 'RM 262', 'Timer'),
    ('CC1IF', 'Compare/capture 1 interrupt flag', 'Se pone en 1 en cada captura del canal 1. Se borra al leer CH1CVR.', 'TIMx_INTFR [1]', 'RM 249, 261', 'Timer'),
    ('CC1OF', 'Compare/capture 1 overcapture flag', 'Llegó otra captura antes de que se leyera la anterior. Se borra escribiendo 0.', 'TIMx_INTFR [9]', 'RM 261', 'Timer'),
    ('UEV', 'Update event', 'Evento de actualización: el contador se recarga (desborde) o se fuerza con UG.', '—', 'RM 256', 'Timer'),
    ('SWEVGR / UG', 'Software Event Generation Register / Update generation', 'Registro para generar eventos por software. UG fuerza una actualización (recarga PSC y el contador).', 'TIMx_SWEVGR [0]', 'RM 262–263', 'Timer'),
    ('CHCTLR1', 'Compare/Capture Control Register 1', 'Configura los canales 1 y 2 como entrada (captura) o salida (comparación).', 'TIMx_CHCTLR1', 'RM 263–266', 'Timer'),
    ('CC1S', 'Compare/capture 1 selection', '"Compare/capture1 input selection": 00 = salida; 01 = entrada desde TI1. Ojo: la pág. 249 dice 10b, pero las págs. 250 y 266 y el SDK dicen 01b.', 'TIMx_CHCTLR1 [1:0]', 'RM 249, 250, 266', 'Timer'),
    ('IC1PSC', 'Input capture 1 prescaler', 'Captura en cada flanco, o cada 2, 4 u 8 flancos.', 'TIMx_CHCTLR1 [3:2]', 'RM 266', 'Timer'),
    ('IC1F', 'Input capture 1 filter', 'Filtro digital: la entrada tiene que mantenerse N muestras para contar como flanco.', 'TIMx_CHCTLR1 [7:4]', 'RM 266', 'Timer'),
    ('CCER', 'Compare/Capture Enable Register', 'Habilita cada canal y elige su polaridad.', 'TIMx_CCER', 'RM 267–268', 'Timer'),
    ('CC1E', 'Compare/capture 1 enable', 'En entrada: permite capturar el contador en CH1CVR.', 'TIMx_CCER [0]', 'RM 268', 'Timer'),
    ('CC1P', 'Compare/capture 1 polarity', 'En entrada: 0 = captura en el flanco de subida; 1 = en el de bajada.', 'TIMx_CCER [1]', 'RM 268', 'Timer'),
    ('CH1CVR', 'Channel 1 compare/capture value register', 'Donde queda el valor capturado (en STM32 se llama CCR1).', 'TIMx_CH1CVR (TIM3: 0x40000434)', 'RM 269', 'Timer'),
    ('SMCFGR', 'Slave Mode Configuration Register', 'Configura qué controla al timer desde afuera (disparo y modo).', 'TIMx_SMCFGR', 'RM 258–259', 'Timer'),
    ('SMS', 'Slave mode selection', '000 = reloj interno; 100 = modo reset: el disparo reinicia el contador (lo usa la etapa 2 de NEU).', 'TIMx_SMCFGR [2:0]', 'RM 259', 'Timer'),
    ('TS', 'Trigger selection', 'Elige la señal de disparo: 101 = "Timer input 1 (TI1FP1) after filtering".', 'TIMx_SMCFGR [6:4]', 'RM 258–259', 'Timer'),
    ('TI1 / TI1FP1', 'Timer input 1 / TI1 filtrada', 'TI1 es la entrada 1 del timer (el pin del canal 1). TI1FP1 es esa señal ya filtrada, tal como llega al canal 1.', '—', 'RM 249–250, 259', 'Timer'),
    ('IC1 / OC1', 'Input capture 1 / Output compare 1', 'El canal 1 usado como entrada (captura) o como salida (comparación).', '—', 'RM 249', 'Timer'),
    ('PWM', 'Pulse-Width Modulation', 'Modulación por ancho de pulso. El modo "PWM input" mide el período y el ancho de una señal con dos canales.', '—', 'RM 250', 'Timer'),
    ('DBGMCU', 'Debug MCU (configuration register)', 'Bits como TIM3_STOP, que congelan un timer cuando el depurador detiene la CPU.', 'DBGMCU_CR', 'RM 622', 'Timer'),
    ('SysTick / STK', 'System tick timer', 'Contador del núcleo que usan Delay_Ms y Delay_Us. Sus registros empiezan con STK_ ("System Count Control Register"…).', '—', 'RM 85, 124', 'Núcleo'),

    # --- GPIO, AFIO y EXTI ---
    ('GPIO', 'General-Purpose Input/Output', 'Pines de entrada y salida de uso general, agrupados en puertos (GPIOA…).', 'GPIOA: 0x40010800', 'RM 129', 'GPIO'),
    ('PAn / PBn / PCn / PDn', 'Port A, pin n…', 'Pin n del puerto A, B, C o D. Por ejemplo, PA6 es el pin 6 del puerto A.', '—', 'DS 23', 'GPIO'),
    ('CFGLR / CFGHR', 'Configuration Register Low / High', 'Modo de los pines 0–7 (low) y 8–15 (high): 4 bits por pin (MODE y CNF).', 'GPIOx_CFGLR', 'RM 145–146', 'GPIO'),
    ('MODE', 'Mode', '00 = entrada; 01, 10 y 11 = salida de 10, 2 y 50 MHz.', 'GPIOx_CFGLR', 'RM 145', 'GPIO'),
    ('INDR / OUTDR', 'Input / Output Data Register', 'Leer los pines y escribir las salidas. En entrada con pull, OUTDR elige pull-up (1) o pull-down (0).', 'GPIOx_INDR / GPIOx_OUTDR', 'RM 146–147', 'GPIO'),
    ('BSHR / BCR', 'Port Set/Reset Register / Port Reset Register', 'Suben (BS) o bajan (BR) bits de salida sin tocar los demás.', 'GPIOx_BSHR / GPIOx_BCR', 'RM 147', 'GPIO'),
    ('IPD / IPU / IN_FLOATING / Out_PP', 'Input Pull-Down / Input Pull-Up / entrada flotante / Output Push-Pull', 'Nombres de modos del SDK (GPIO_Mode_IPD…). Push-pull: la salida empuja a 3,3 V y a 0 V.', 'ch32v20x_gpio.h', 'SDK', 'GPIO'),
    ('AF', 'Alternate Function', 'Función alternativa de un pin, por ejemplo PA6 = TIM3_CH1 o PA9 = USART1_TX.', '—', 'RM 130 · DS 24', 'GPIO'),
    ('AFIO', 'Alternate Function IO', 'Bloque que elige las funciones alternativas, los remapeos y el puerto de cada línea EXTI.', 'Base 0x40010000', 'RM 148', 'GPIO'),
    ('AFIO_EXTICRn', 'External Interrupt Configuration Register n', 'Elige de qué puerto viene cada línea EXTI. EXTICR2 cubre las líneas 4 a 7.', 'AFIO_EXTICR2: 0x4001000C', 'RM 155–157', 'GPIO'),
    ('AFIO_PCFR1 / xxx_RM', 'Remap Register 1 / remap', 'Remapeos: mover una función a otros pines. TIM3_RM = 00 deja TIM3_CH1 en PA6. No confundir con RM, el manual.', 'AFIO_PCFR1', 'RM 136, 149', 'GPIO'),
    ('EXTI', 'External Interrupt and Event Controller', 'Detecta flancos en los pines (o eventos internos) y pide una interrupción.', 'Base 0x40010400', 'RM 99', 'EXTI'),
    ('EXTIn', 'External interrupt line n', 'Línea n: puede venir del pin n de cualquier puerto, pero de uno solo a la vez.', '—', 'RM 100, 130', 'EXTI'),
    ('EXTI9_5', 'EXTI lines 9 to 5', 'Una sola interrupción compartida por las líneas 5 a 9 (vector n.º 39).', '—', 'RM 89', 'EXTI'),
    ('INTENR / EVENR', 'Interrupt Enable / Event Enable Register', 'Habilitan cada línea como interrupción o como evento.', 'EXTI_INTENR 0x40010400', 'RM 101', 'EXTI'),
    ('RTENR / FTENR', 'Rising / Falling Edge Trigger Enable Register', 'Eligen si cada línea se dispara con el flanco de subida, el de bajada o ambos.', 'EXTI 0x40010408 / 0x4001040C', 'RM 102', 'EXTI'),
    ('SWIEVR', 'Software Interrupt Event Register', 'Dispara una línea EXTI por software.', 'EXTI 0x40010410', 'RM 102', 'EXTI'),

    # --- Interrupciones y núcleo ---
    ('PFIC', 'Programmable Fast Interrupt Controller', 'Controlador de interrupciones del núcleo QingKe: prioridades, anidamiento y respuesta rápida.', '—', 'RM 85 · DS 16', 'Interrupción'),
    ('NVIC', 'Nested Vectored Interrupt Controller', 'El controlador de interrupciones de los ARM Cortex-M. En el SDK de WCH las funciones conservan ese nombre (NVIC_Init), aunque configuran el PFIC.', '—', 'RM 85', 'Interrupción'),
    ('IRQ / IRQn', 'Interrupt Request / interrupt number', 'Pedido de interrupción, y su número en la tabla de vectores (EXTI9_5_IRQn = 39, TIM3_IRQn = 45).', 'ch32v20x.h', 'RM 88–89', 'Interrupción'),
    ('ISR / IRQHandler', 'Interrupt Service Routine', 'La función que atiende una interrupción. Su nombre debe coincidir con la tabla de vectores del arranque (startup_ch32v20x_D6.S); si no, la interrupción cae en un lazo infinito.', 'startup_ch32v20x_D6.S', 'Proyecto', 'Interrupción'),
    ('VTF', 'Vector Table Free', 'Mecanismo del PFIC para 4 interrupciones muy rápidas, sin pasar por la tabla de vectores.', '—', 'RM 85', 'Interrupción'),
    ('NMI', 'Non-Maskable Interrupt', 'Interrupción que no se puede desactivar.', 'Vector n.º 2', 'RM 88', 'Interrupción'),
    ('RISC-V', '(arquitectura abierta de conjunto de instrucciones)', 'La arquitectura del núcleo QingKe.', '—', 'DS 64', 'Núcleo'),
    ('ISA', 'Instruction Set Architecture', 'El conjunto de instrucciones que entiende un procesador.', '—', '—', 'Núcleo'),
    ('QingKe V4', '(núcleo de WCH)', 'Núcleo RISC-V del CH32V203. Según la regla de nombres, el V20x lleva un "QingKe V4 non-floating-point core".', '—', 'DS 64', 'Núcleo'),
    ('RV32IMAC', 'RISC-V de 32 bits + extensiones I, M, A y C', 'I = enteros, M = multiplicación y división, A = operaciones atómicas, C = instrucciones comprimidas de 16 bits. No tiene F/D (punto flotante). OpenOCD lo lee en misa = 0x40901105.', '—', 'Proyecto (CLK 1c)', 'Núcleo'),
    ('FPU', 'Floating-Point Unit', 'Unidad de punto flotante. El CH32V203 no tiene, por eso la neurona de NEU usa enteros.', '—', 'DS 64', 'Núcleo'),
    ('CSR', 'Control and Status Register (RISC-V)', 'Registros especiales del núcleo: misa, mtvec, mepc, mcause, dcsr…', '—', 'RM 119–120', 'Núcleo'),
    ('misa / mtvec / mepc / mcause', 'Machine ISA / trap-vector base / exception PC / cause', 'Extensiones del núcleo; dirección de la tabla de vectores; dónde ocurrió una excepción; y por qué (3 = breakpoint).', 'CSR', 'RM 120 · [R20]', 'Núcleo'),
    ('dcsr', 'Debug Control and Status Register', 'Registro del modo de depuración (paso a paso, causa de la detención).', 'CSR', 'Proyecto (CLK 1c)', 'Núcleo'),
    ('ebreak / c.ebreak', 'Environment break (instrucción)', 'Instrucción de breakpoint; la comprimida vale 0x9002. En el CLK 1c quedaron dos pegadas en la flash.', '—', 'Proyecto (CLK 1c)', 'Núcleo'),
    ('PC (registro)', 'Program Counter', 'La dirección de la instrucción que se está ejecutando. No confundir con el puerto C (PC13…).', '—', '—', 'Núcleo'),

    # --- Comunicación serie ---
    ('UART / USART', 'Universal (Synchronous) Asynchronous Receiver-Transmitter', 'Puerto serie. USART también puede trabajar con reloj (síncrono).', '—', 'RM 293', 'Serie'),
    ('USART1', '—', 'El puerto serie del printf: TX = PA9, hacia el RX del WCH-LinkE.', 'PA9 (TX), PA10 (RX)', 'DS 25', 'Serie'),
    ('BRR', 'Baud Rate Register', 'Divisor de la velocidad: DIV_Mantissa[11:0] y DIV_Fraction[3:0].', 'USARTx_BRR', 'RM 303', 'Serie'),
    ('USARTDIV', 'USART divider', 'USARTDIV = f_PCLK / (16 × baudios). Lo que se escribe en BRR, con 4 bits de fracción.', '—', 'RM 294–295', 'Serie'),
    ('TX / RX', 'Transmit / Receive', 'Transmisión y recepción.', '—', '—', 'Serie'),
    ('8N1', '8 bits, No parity, 1 stop bit', 'Formato de trama: 8 bits de datos, sin paridad, 1 bit de parada. 10 bits por carácter, contando el de inicio.', '—', '—', 'Serie'),
    ('SPI / I2C', 'Serial Peripheral Interface / Inter-Integrated Circuit', 'Otros buses serie, con su propio reloj (SPI) o con dirección (I2C).', '—', 'RM 310, 330', 'Serie'),
    ('USB / CDC', 'Universal Serial Bus / Communication Device Class', 'El WCH-LinkE se presenta como un puerto serie USB (clase CDC): /dev/ttyACM0 en Linux, COMx en Windows.', '—', 'Proyecto', 'Serie'),

    # --- Chip y placa ---
    ('MCU', 'Microcontroller Unit', 'Microcontrolador: CPU, memoria y periféricos en un solo chip.', '—', '—', 'Placa'),
    ('LQFP32', 'Low-profile Quad Flat Package, 32 pines', 'El encapsulado de tu chip (la T del nombre).', '—', 'DS 21, 64', 'Placa'),
    ('CH32V20x_D6', '(familia de WCH)', 'La familia del K8T6 dentro del V20x: define el arranque (startup_ch32v20x_D6.S) y la tabla de vectores (Tabla 9-2).', '—', 'RM 88', 'Placa'),
    ('EVT', '(placa o paquete de evaluación de WCH)', 'La placa de desarrollo (CH32V203K-R0) y el paquete de ejemplos y documentos (CH32V20xEVT.ZIP).', '—', 'R1 · L13', 'Placa'),
    ('NRST', 'Reset (la N indica activo en bajo)', 'Pin de reset: con 0 V el chip se reinicia. Pin 4; en la placa, el pulsador S1.', 'Pin 4', 'DS 23', 'Placa'),
    ('BOOT0', 'Boot mode 0', 'Elige desde dónde arranca el chip al encenderse.', 'Header P2', 'R1', 'Placa'),
    ('VDD / VDDA / VSS / VBAT', 'Alimentación digital / analógica / tierra / batería', 'VBAT (respaldo con pila) no existe en el LQFP32.', '—', 'DS 23', 'Placa'),
    ('GND', 'Ground', 'Tierra, 0 V. Dos placas conectadas deben compartirla.', '—', '—', 'Placa'),
    ('LDO', 'Low-Dropout regulator', 'Regulador de baja caída: U1 en tu placa (5 V → 3,3 V). El chip tiene además uno interno (LDOTRIM en EXTEN_CTR).', 'U1', 'rec. 3 · RM 618', 'Placa'),
    ('LED', 'Light-Emitting Diode', 'LED1 y LED2 de la placa: solo se encienden si les pones un jumper a un GPIO.', 'Header P1', 'R1', 'Placa'),
    ('Y1, C7, U1, S1, R2, F1…', 'Designadores del esquemático', 'Y = cristal, C = condensador, U = circuito integrado, S = pulsador o interruptor, R = resistencia, F = fusible, P = conector.', '—', 'rec. 3', 'Placa'),
    ('SWD / SWDIO / SWCLK', 'Serial Wire Debug / datos / reloj', 'Interfaz de programación y depuración de 2 hilos: SWDIO = PA13, SWCLK = PA14.', 'PA13, PA14', 'R12', 'Placa'),
    ('SDI', '(transporte de depuración de WCH)', 'El nombre del transporte que usa el OpenOCD de WCH ("transport sdi").', '—', 'Proyecto', 'Herramienta'),

    # --- Herramientas ---
    ('WCH', '(marca de Nanjing Qinheng Microelectronics)', 'El fabricante del chip y de la placa.', '—', '—', 'Herramienta'),
    ('WCH-LinkE', '—', 'El programador y depurador. Tiene que estar en modo RISC-V (1a86:8010).', '—', 'R12', 'Herramienta'),
    ('MRS2', 'MounRiver Studio II', 'El entorno de desarrollo (IDE) de WCH, basado en VS Code.', '—', 'R5', 'Herramienta'),
    ('IDE / CLI', 'Integrated Development Environment / Command-Line Interface', 'Programa gráfico de desarrollo / trabajo desde la terminal.', '—', '—', 'Herramienta'),
    ('SDK', 'Software Development Kit', 'La biblioteca de periféricos de WCH (Peripheral/, ch32v20x_*.c/h).', '—', 'L1', 'Herramienta'),
    ('OpenOCD', 'Open On-Chip Debugger', 'Servidor que habla con el WCH-LinkE para flashear y depurar (puerto 3333 para GDB).', '—', 'L4', 'Herramienta'),
    ('GDB', 'GNU Debugger', 'El depurador de línea de comandos (riscv-none-embed-gdb).', '—', '[R21]', 'Herramienta'),
    ('ELF / HEX', 'Executable and Linkable Format / Intel HEX', 'Archivos del programa compilado: el .elf tiene los símbolos para depurar; el .hex es el que se graba.', 'obj/', '—', 'Herramienta'),
    ('CRLF / GBK', 'Carriage Return + Line Feed / codificación china', 'Saltos de línea de Windows que usan los archivos de WCH / la codificación con que MRS2 abre los archivos (por eso, comentarios sin tildes).', '—', 'Proyecto', 'Herramienta'),
    ('AUR', 'Arch User Repository', 'Repositorio comunitario de Arch: de ahí vienen MRS2 y el toolchain (con yay).', '—', 'R8, R9', 'Herramienta'),

    # --- Proyecto y neuromórfico ---
    ('CLK / NEU', 'Clock / neuronas', 'Los temas de estudio del proyecto: CLK_CH32V203K8T_v1a…v6 (el reloj) y NEU_CH32V203K8T_v1… (neuronas y spikes).', 'firmware/manual/', 'Proyecto', 'Proyecto'),
    ('E1 … E4', 'Experimentos', 'E1: calibración; E2: curva de HSITRIM (E2b y E2c: el HSE acelera y engancha al HSI); E3: tolerancia de la UART; E4: dos placas (pendiente, etapas 4–6 de NEU).', 'claude/RelojHSI', 'Conceptos, pasos 10–11', 'Proyecto'),
    ('Spike', '(espiga, potencial de acción)', 'El pulso con que se comunican las neuronas. Lleva la información en cuándo ocurre, no en su forma.', '—', 'Guía NEU', 'Proyecto'),
    ('ISI', 'Inter-Spike Interval', 'Tiempo entre dos spikes seguidos.', '—', 'Guía NEU', 'Proyecto'),
    ('LIF', 'Leaky Integrate-and-Fire', 'Modelo de neurona que integra entradas, pierde carga con el tiempo (la fuga) y dispara al pasar un umbral.', '—', '[R22, §1.3]', 'Proyecto'),
    ('GALS', 'Globally Asynchronous, Locally Synchronous', 'Islas síncronas, cada una con su reloj, que se comunican sin un reloj global. Así sería tu red de CH32 con HSI.', '—', '[R17]', 'Proyecto'),
    ('RM / DS', 'Reference Manual / Datasheet', 'Los dos documentos principales de WCH: el manual de la familia (627 págs.) y la hoja de datos del CH32V203 (64 págs.).', 'docs/', 'R14, R15', 'Documento'),
    ('R# / L#', 'Referencia web / local', 'IDs de docs/referencias.md, con los que se citan las fuentes en la bitácora.', 'docs/referencias.md', '—', 'Documento'),
]

PIEZAS = [
    ('ON', 'on', 'Encender. Lo escribe el software.', 'HSION, PLLON'),
    ('RDY', 'ready', 'Listo. Lo escribe el hardware cuando el bloque está estable.', 'HSIRDY, PLLRDY'),
    ('EN', 'enable', 'Habilitar (un reloj, un contador, una salida).', 'TIM3EN, CEN, CC1E'),
    ('PRE', 'prescaler', 'Divisor de frecuencia.', 'HPRE, PPRE1, HSIPRE'),
    ('MUL', 'multiplication factor', 'Multiplicador.', 'PLLMUL'),
    ('SRC', 'source', 'Fuente: de dónde viene la señal.', 'PLLSRC'),
    ('SEL', 'selection', 'Selector.', 'RTCSEL'),
    ('…S (al final)', 'status', 'Estado: la confirmación del hardware.', 'SWS'),
    ('BYP', 'bypass', 'Saltar el oscilador y usar una señal externa.', 'HSEBYP'),
    ('CAL / TRIM', 'calibration / trimming', 'Calibración de fábrica / ajuste fino del usuario.', 'HSICAL, HSITRIM'),
    ('RST', 'reset', 'Reiniciar.', 'BDRST'),
    ('IE / IF / OF / C', 'interrupt enable / flag / overcapture flag / clear', 'Habilita una interrupción / bandera que la indica / bandera de dato perdido / borrar.', 'UIE, CC1IF, CC1OF, CSSC'),
    ('CTLR / CFGR', 'control / configuration register', 'Registro de control / de configuración.', 'RCC_CTLR, RCC_CFGR0'),
    ('INTENR / INTFR', 'interrupt enable / flag register', 'Registro que habilita interrupciones / registro de banderas.', 'EXTI_INTENR, TIMx_INTFR'),
    ('PCENR', 'peripheral clock enable register', 'Registro que habilita relojes de periféricos.', 'RCC_APB2PCENR'),
    ('CVR', 'compare/capture value register', 'Registro del valor de comparación o captura.', 'CH1CVR'),
    ('x, n', '(número)', 'Uno de varios: TIMx = TIM1, TIM2…; EXTIn = EXTI0…EXTI15.', 'TIMx_CNT, EXTIn'),
    ('[m:n]', '(rango de bits)', 'Campo de varios bits, del bit m al n.', 'HSITRIM[4:0] = bits 7:3'),
    ('R8_ / R16_ / R32_', '(prefijo del RM)', 'Ancho del registro en bits.', 'R32_RCC_CTLR'),
    ('RW / RO / WO / RW0', 'read-write / read-only / write-only / …', 'Acceso: lectura y escritura / solo lectura / solo escritura / se borra escribiendo 0.', 'columna Access del RM'),
    ('REG.CAMPO', '(notación)', 'El campo CAMPO del registro REG.', 'RCC_CFGR0.SW'),
]

NOMBRE_CHIP = [
    ('CH32', 'Familia de microcontroladores de 32 bits de WCH'),
    ('V', 'Núcleo QingKe RISC-V, de uso general'),
    ('2', 'Núcleo QingKe V4 sin punto flotante, hasta 144 MHz'),
    ('03', 'Subfamilia de uso general'),
    ('K', '32 pines'),
    ('8', '64 KB de flash'),
    ('T', 'Encapsulado LQFP'),
    ('6', 'Rango de temperatura de −40 a 85 °C (industrial)'),
]

TEMAS_COLOR = {'Reloj': '#fff3b0', 'RCC': '#ffe7a3', 'Respaldo': '#e3f2fd', 'Timer': '#e8f5e9', 'GPIO': '#f3e5f5',
               'EXTI': '#f3e5f5', 'Interrupción': '#fce4ec', 'Núcleo': '#ede7f6', 'Serie': '#e0f7fa',
               'Placa': '#efebe9', 'Herramienta': '#eceff1', 'Proyecto': '#f1f8e9', 'Unidad': '#eceff1',
               'Documento': '#eceff1'}


def clave(sigla):
    """Orden alfabético sin tildes, ignorando mayúsculas y signos."""
    s = unicodedata.normalize('NFD', sigla).encode('ascii', 'ignore').decode().upper()
    return ''.join(c for c in s if c.isalnum() or c == ' ')


def html_glosario():
    filas, letra = [], None
    for sigla, viene, que, donde, fuente, tema in sorted(SIGLAS, key=lambda e: clave(e[0])):
        inicial = clave(sigla)[0]
        if inicial != letra:
            letra = inicial
            filas.append(f"<tr class='letra'><td colspan='5'>{letra}</td></tr>")
        filas.append(
            f"<tr><td class='s' style='background:{TEMAS_COLOR[tema]}'><b>{html.escape(sigla)}</b>"
            f"<div class='tema'>{tema}</div></td><td class='v'>{html.escape(viene)}</td><td>{que}</td>"
            f"<td class='d'>{html.escape(donde)}</td><td class='f'>{html.escape(fuente)}</td></tr>")
    piezas = '\n'.join(f"<tr><td><b>{html.escape(a)}</b></td><td><i>{html.escape(b)}</i></td><td>{html.escape(c)}</td>"
                       f"<td><code>{html.escape(d)}</code></td></tr>" for a, b, c, d in PIEZAS)
    nombre = ''.join(f"<td><div class='seg'>{html.escape(a)}</div><div class='exp'>{html.escape(b)}</div></td>"
                     for a, b in NOMBRE_CHIP)
    leyenda = ' '.join(f"<span class='chip' style='background:{c}'>{t}</span>" for t, c in TEMAS_COLOR.items())
    plantilla = (Path(__file__).parent / 'plantilla.html').read_text(encoding='utf-8')
    return (plantilla.replace('{{PIEZAS}}', piezas).replace('{{NOMBRE}}', nombre)
            .replace('{{LEYENDA}}', leyenda).replace('{{FILAS}}', '\n'.join(filas))
            .replace('{{N}}', str(len(SIGLAS))).replace('{{FECHA}}', FECHA))


def numerar(lector):
    """Agrega el pie con el número de página a cada hoja."""
    base = Path('/usr/share/fonts/liberation')
    pdfmetrics.registerFont(TTFont('Sans', str(base / 'LiberationSans-Regular.ttf')))
    escritor, total = PdfWriter(), len(lector.pages)
    for i, pagina in enumerate(lector.pages):
        ancho, alto = float(pagina.mediabox.width), float(pagina.mediabox.height)
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=(ancho, alto))
        c.setFont('Sans', 7)
        c.setFillColor(HexColor('#7b8794'))
        c.drawString(36, 20, 'Glosario de siglas · CH32V203K8T6 · proyecto computador neuromórfico')
        c.drawRightString(ancho - 36, 20, f'{i + 1} de {total}')
        c.save()
        pagina.merge_page(PdfReader(io.BytesIO(buffer.getvalue())).pages[0])
        escritor.add_page(pagina)
    return escritor


def main():
    chromium = shutil.which('chromium') or shutil.which('chromium-browser') or os.environ.get('CHROME')
    with tempfile.TemporaryDirectory() as tmp:
        entrada, salida = Path(tmp) / 'glosario.html', Path(tmp) / 'glosario.pdf'
        entrada.write_text(html_glosario(), encoding='utf-8')
        subprocess.run([chromium, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                        f'--print-to-pdf={salida}', entrada.as_uri()], check=True, capture_output=True)
        escritor = numerar(PdfReader(io.BytesIO(salida.read_bytes())))
    escritor.add_metadata({'/Title': 'Glosario de siglas del CH32V203K8T6',
                           '/Author': 'Proyecto computador neuromórfico (armado con Claude Code)'})
    with open(SALIDA, 'wb') as f:
        escritor.write(f)
    print(f'{SALIDA} ({len(escritor.pages)} páginas, {len(SIGLAS)} entradas)')


if __name__ == '__main__':
    main()
