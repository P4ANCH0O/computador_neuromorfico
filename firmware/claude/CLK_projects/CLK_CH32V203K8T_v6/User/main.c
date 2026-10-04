/********************************** (C) COPYRIGHT *******************************
 * File Name          : main.c
 * Author             : WCH
 * Version            : V1.0.0
 * Date               : 2021/06/06
 * Description        : Main program body.
 *********************************************************************************
 * Copyright (c) 2021 Nanjing Qinheng Microelectronics Co., Ltd.
 * Attention: This software (modified or not) and binary are used for 
 * microcontroller manufactured by Nanjing Qinheng Microelectronics.
 *******************************************************************************/

/*
 *@Note
 *USART Print debugging routine:
 *USART1_Tx(PA9).
 *This example demonstrates using USART1(PA9) as a print debug port output.
 *
 *Paso 6 (guia: README.md de CLK_CH32V203K8T_v1a): HSE encendido y apagado.
 *6a: regla = LSI (no depende del cristal). Para HSITRIM de 15 a 21 se mide el
 *    HSI con el HSE apagado, encendido y apagado: (a + c - 2b) / 2b es cuanto
 *    se acelera el HSI con el cristal oscilando.
 *6b: regla = HSE. Prueba de fase de 64 ventanas (32 s) en los trims 17, 18 y
 *    19: si el HSI esta enganchado, el RTC cuenta exactamente 500 000 tics y
 *    las ventanas no se repiten.
 *6c: regla = HSE. MCO = HSI en PA8 apagado, encendido y apagado: cambia el HSI?
 */

/* debug.h trae printf por la UART y Delay_Ms/Delay_Us. A traves de
 * ch32v20x.h trae tambien todos los registros y mascaras del chip. */
#include "debug.h"

/* Global typedef */

/* Global define */

/* Division del HSE para el RTC con RTCSEL = 11. La nota de RTCSEL
 * [RM pag. 56] dice que en los CH32V20x_D6 es 512 o 128 segun el lote del
 * chip; en este chip se midio 512 (claude/RelojHSI_CH32V203K8T). */
#define RTC_DIV          512
/* Tics del RTC en 1 segundo exacto: 8 000 000 / 512 = 15 625 */
#define TICS_POR_SEGUNDO (HSE_VALUE / RTC_DIV)
/* Ventana de TIM1, en ms "segun el HSI" */
#define VENTANA_MS       500
/* TIM1 cuenta tics de 100 us: 10 000 por segundo */
#define TIC_TIM1_HZ      10000
/* Perilla HSITRIM: 5 bits, 16 es el valor de fabrica [RM pag. 42] */
#define TRIM_MAX         31
#define TRIM_FABRICA     16
/* 6a: trims alrededor del 18 y ventanas por medicion (8 x 500 ms) */
#define TRIM_DESDE       15
#define TRIM_HASTA       21
#define VENTANAS_LSI     8
/* 6b: ventanas de la prueba de fase (64 x 500 ms = 32 s) */
#define VENTANAS_FASE    64
/* 6c: ventanas por medicion con MCO apagado o encendido */
#define VENTANAS_MCO     8
/* Cuanto se espera, como maximo, a que arranque el cristal */
#define HSE_TIMEOUT_MS   500

/* Global Variable */

/* Las escribe la interrupcion de TIM1 y las lee main(). 'volatile' obliga al
 * compilador a leerlas de memoria cada vez: si no, en el while de
 * esperar_ventana() podria quedarse con una copia vieja en un registro. */
volatile uint32_t rtc_anterior = 0;   /* lectura del RTC al final de la ventana anterior */
volatile uint32_t tics_ventana = 0;   /* tics del RTC en la ultima ventana completa     */
volatile uint32_t ventanas = 0;       /* ventanas terminadas                            */

/* Posicion actual de la perilla HSITRIM */
uint8_t trim_actual = TRIM_FABRICA;

/* Atributo propio de WCH para rutinas de interrupcion (igual que en
 * User/ch32v20x_it.c): guarda y restaura los registros por hardware */
void TIM1_UP_IRQHandler(void) __attribute__((interrupt("WCH-Interrupt-fast")));

/*********************************************************************
 * @fn      TIM1_UP_IRQHandler
 *
 * @brief   Paso 3b: fin de una ventana de TIM1 (evento de actualizacion).
 *          Solo lee el RTC, guarda la diferencia y borra la bandera: una
 *          rutina de interrupcion debe ser corta (nada de printf aqui).
 *
 * @return  none
 */
void TIM1_UP_IRQHandler(void)
{
    /* RTC_GetCounter() de WCH relee CNTH/CNTL para no equivocarse cuando CNTL
     * da la vuelta (ch32v20x_rtc.c), asi que sirve dentro de la interrupcion */
    uint32_t ahora = RTC_GetCounter();

    tics_ventana = ahora - rtc_anterior;   /* resta sin signo: sirve aunque el contador de la vuelta */
    rtc_anterior = ahora;
    ventanas++;
    TIM_ClearITPendingBit(TIM1, TIM_IT_Update);   /* UIF = 0; si no, la interrupcion se repite */
}

/*********************************************************************
 * @fn      imprimir_registros_reloj
 *
 * @brief   Paso 1: imprime RCC_CTLR, RCC_CFGR0 y EXTEN_CTR, primero el
 *          valor crudo (hex) y despues cada campo por separado.
 *          Cada campo se extrae con (registro & MASCARA) >> posicion
 *          (explicado con un ejemplo en CLK_CH32V203K8T_v1a/User/main.c).
 *
 * @return  none
 */
void imprimir_registros_reloj(void)
{
    /* Cada registro se lee una sola vez, para que todos los campos impresos
     * sean del mismo instante */
    uint32_t ctlr = RCC->CTLR;          /* Clock Control Register         [RM pag. 41-42]   */
    uint32_t cfgr0 = RCC->CFGR0;        /* Clock Configuration Register 0 [RM pag. 43-45]   */
    uint32_t exten = EXTEN->EXTEN_CTR;  /* Extended Control Register      [RM pag. 618-619] */

    printf("RCC_CTLR  = 0x%08x\r\n", (unsigned)ctlr);
    printf("  HSION=%u HSIRDY=%u HSITRIM=%u HSICAL=%u\r\n",
           (unsigned)((ctlr & RCC_HSION) >> 0),     /* 0x00000001: bit 0       */
           (unsigned)((ctlr & RCC_HSIRDY) >> 1),    /* 0x00000002: bit 1       */
           (unsigned)((ctlr & RCC_HSITRIM) >> 3),   /* 0x000000F8: bits 7..3   */
           (unsigned)((ctlr & RCC_HSICAL) >> 8));   /* 0x0000FF00: bits 15..8  */
    printf("  HSEON=%u HSERDY=%u PLLON=%u PLLRDY=%u\r\n",
           (unsigned)((ctlr & RCC_HSEON) >> 16),    /* 0x00010000: bit 16      */
           (unsigned)((ctlr & RCC_HSERDY) >> 17),   /* 0x00020000: bit 17      */
           (unsigned)((ctlr & RCC_PLLON) >> 24),    /* 0x01000000: bit 24      */
           (unsigned)((ctlr & RCC_PLLRDY) >> 25));  /* 0x02000000: bit 25      */
    printf("RCC_CFGR0 = 0x%08x\r\n", (unsigned)cfgr0);
    printf("  SWS=%u (0=HSI 1=HSE 2=PLL)  PLLSRC=%u (0=HSI 1=HSE)  PLLMUL=%u (campo)\r\n",
           (unsigned)((cfgr0 & RCC_SWS) >> 2),      /* 0x0000000C: bits 3..2   */
           (unsigned)((cfgr0 & RCC_PLLSRC) >> 16),  /* 0x00010000: bit 16      */
           (unsigned)((cfgr0 & RCC_PLLMULL) >> 18)); /* 0x003C0000: bits 21..18 */
    printf("EXTEN_CTR.HSIPRE=%u\r\n",
           (unsigned)((exten & EXTEN_PLL_HSI_PRE) >> 4)); /* 0x00000010: bit 4 */
}

/*********************************************************************
 * @fn      imprimir_bdctlr
 *
 * @brief   Paso 2a: imprime RCC_BDCTLR, el control del dominio de respaldo,
 *          con sus campos del RTC [RM pag. 55-56].
 *
 * @return  none
 */
void imprimir_bdctlr(void)
{
    uint32_t bd = RCC->BDCTLR;

    printf("RCC_BDCTLR = 0x%08x\r\n", (unsigned)bd);
    printf("  RTCSEL=%u (0=nada 1=LSE 2=LSI 3=HSE dividido)  RTCEN=%u  BDRST=%u\r\n",
           (unsigned)((bd & RCC_RTCSEL) >> 8),      /* 0x00000300: bits 9..8   */
           (unsigned)((bd & RCC_RTCEN) >> 15),      /* 0x00008000: bit 15      */
           (unsigned)((bd & RCC_BDRST) >> 16));     /* 0x00010000: bit 16      */
}

/*********************************************************************
 * @fn      esperar_flag
 *
 * @brief   Espera un flag de RCC (por ejemplo HSERDY), con un limite de
 *          HSE_TIMEOUT_MS por si el cristal no arranca.
 *
 * @return  ms que tardo, o -1 si no llego
 */
int esperar_flag(uint8_t flag)
{
    int t;

    for(t = 0; RCC_GetFlagStatus(flag) == RESET; t++)
    {
        if(t >= HSE_TIMEOUT_MS)
        {
            return -1;
        }
        Delay_Ms(1);
    }
    return t;
}

/*********************************************************************
 * @fn      rtc_init
 *
 * @brief   Enciende la regla con la fuente pedida, con prescaler 0:
 *          RCC_RTCCLKSource_HSE_Div128 (HSE/512 = 15 625 Hz en este chip) o
 *          RCC_RTCCLKSource_LSI (~40 kHz, no depende del cristal). Cada
 *          llamada resetea el dominio de respaldo: RTCSEL solo se puede
 *          cambiar despues de un BDRST [RM pag. 56]. El reloj del sistema no
 *          cambia: sigue en el PLL alimentado por el HSI.
 *
 * @return  ms que tardo el oscilador en arrancar, o -1 si no arranco
 */
int rtc_init(uint32_t fuente)
{
    int t;

    /* 1) Reloj para las interfaces PWR y BKP, que estan en el bus APB1 */
    RCC_APB1PeriphClockCmd(RCC_APB1Periph_PWR | RCC_APB1Periph_BKP, ENABLE);

    /* 2) PWR_CTLR.DBP = 1: permite escribir el dominio de respaldo
     *    (RCC_BDCTLR y los registros del RTC) [RM pag. 27] */
    PWR_BackupAccessCmd(ENABLE);

    /* 3) Reset del dominio de respaldo (RCC_BDCTLR.BDRST). Hace falta porque
     *    RTCSEL no se puede cambiar una vez elegido [RM pag. 56], y el dominio
     *    de respaldo no se borra con el reset ni al flashear [RM pag. 31] */
    BKP_DeInit();

    /* 4) Enciende el oscilador de la regla y espera su bandera RDY:
     *    LSI (LSION/LSIRDY, RSTSCKR[0]/[1]) o el cristal (HSEON/HSERDY) */
    if(fuente == RCC_RTCCLKSource_LSI)
    {
        RCC_LSICmd(ENABLE);
        t = esperar_flag(RCC_FLAG_LSIRDY);
    }
    else
    {
        RCC_HSEConfig(RCC_HSE_ON);
        t = esperar_flag(RCC_FLAG_HSERDY);
    }
    if(t < 0)
    {
        return -1;
    }

    /* 5) RTCSEL = 10 (LSI) u 11 (HSE dividido; la constante dice Div128,
     *    pero en este chip divide por 512, ver RTC_DIV) */
    RCC_RTCCLKConfig(fuente);

    /* 6) RTCEN = 1: enciende el reloj del RTC */
    RCC_RTCCLKCmd(ENABLE);

    /* 7) Espera RTOFF (ultima escritura terminada) y RSF (registros del RTC
     *    sincronizados con el bus APB1) [RM pag. 73] */
    RTC_WaitForLastTask();
    RTC_WaitForSynchro();

    /* 8) Prescaler 0: el RTC divide por (prescaler + 1) = 1, asi que el
     *    contador avanza con cada tic de RTCCLK [RM pag. 74] */
    RTC_SetPrescaler(0);
    RTC_WaitForLastTask();

    return t;
}

/*********************************************************************
 * @fn      tim1_ventana_init
 *
 * @brief   Paso 3a: TIM1 interrumpe al final de cada ventana de VENTANA_MS.
 *          Tic = (PSC + 1) / TIMxCLK = 100 us; ventana = (ATRLR + 1) tics
 *          [RM pag. 214 y 238]. TIMxCLK = PCLK2 porque PPRE2 = /1 (con otro
 *          prescaler el timer recibiria el doble, ver lamina 4).
 *
 * @return  none
 */
void tim1_ventana_init(void)
{
    TIM_TimeBaseInitTypeDef base = {0};
    NVIC_InitTypeDef nvic = {0};
    RCC_ClocksTypeDef relojes;

    /* Frecuencias calculadas a partir de los registros (nominales: 96 MHz) */
    RCC_GetClocksFreq(&relojes);

    /* 1) Reloj para TIM1: APB2PCENR.TIM1EN [11] */
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_TIM1, ENABLE);

    /* 2) a 4) Base de tiempo: tic de 100 us, ventana de 5000 tics, sin
     *    repeticion, cuenta ascendente. ARR = N - 1 para que la ventana tenga
     *    exactamente N tics (el contador va de 0 a ARR) */
    base.TIM_Prescaler = relojes.PCLK2_Frequency / TIC_TIM1_HZ - 1;   /* 9599 */
    base.TIM_Period = VENTANA_MS * TIC_TIM1_HZ / 1000 - 1;            /* 4999 */
    base.TIM_ClockDivision = TIM_CKD_DIV1;
    base.TIM_CounterMode = TIM_CounterMode_Up;
    base.TIM_RepetitionCounter = 0;
    TIM_TimeBaseInit(TIM1, &base);

    /* 5) TIM_TimeBaseInit() escribe UG para cargar el PSC y eso deja UIF = 1:
     *    sin borrarla, la interrupcion saltaria apenas se habilita */
    TIM_ClearITPendingBit(TIM1, TIM_IT_Update);

    /* 6) Interrupcion de actualizacion: en el timer (UIE) y en el PFIC */
    nvic.NVIC_IRQChannel = TIM1_UP_IRQn;
    nvic.NVIC_IRQChannelPreemptionPriority = 1;
    nvic.NVIC_IRQChannelSubPriority = 1;
    nvic.NVIC_IRQChannelCmd = ENABLE;
    NVIC_Init(&nvic);
    TIM_ITConfig(TIM1, TIM_IT_Update, ENABLE);

    /* 7) Primera lectura del RTC y arranque del contador (CEN = 1) */
    rtc_anterior = RTC_GetCounter();
    TIM_Cmd(TIM1, ENABLE);
}

/*********************************************************************
 * @fn      esperar_ventana
 *
 * @brief   Paso 3c: espera a que la interrupcion cierre la ventana en curso.
 *
 * @return  tics del RTC en esa ventana
 */
uint32_t esperar_ventana(void)
{
    uint32_t n = ventanas;

    while(ventanas == n)
    {
    }
    return tics_ventana;
}

/*********************************************************************
 * @fn      hsi_hz
 *
 * @brief   Paso 2b: frecuencia del HSI a partir de los tics del RTC
 *          contados durante "ms" milisegundos medidos con el HSI.
 *          f_HSI = 8 MHz x (tics esperados / tics contados).
 *          Se calcula en 64 bits porque 8 000 000 x 15 625 no cabe en 32.
 *
 * @return  f_HSI en Hz
 */
uint32_t hsi_hz(uint32_t tics, uint32_t ms)
{
    uint64_t num = (uint64_t)HSI_VALUE * TICS_POR_SEGUNDO * ms;
    uint64_t den = (uint64_t)tics * 1000;

    return (uint32_t)((num + den / 2) / den);   /* + den/2 = redondeo */
}

/*********************************************************************
 * @fn      ppm_de
 *
 * @brief   Cuanto se aleja 'valor' de 'nominal', en partes por millon.
 *
 * @return  error en ppm
 */
int32_t ppm_de(uint32_t valor, uint32_t nominal)
{
    return (int32_t)(((int64_t)valor - nominal) * 1000000 / nominal);
}

/*********************************************************************
 * @fn      imprimir_ppm
 *
 * @brief   Imprime un error en ppm y en porcentaje con 2 decimales:
 *          "-5000 ppm = -0.50 %". Solo usa enteros: con --specs=nano.specs,
 *          printf no imprime float.
 *
 * @return  none
 */
void imprimir_ppm(int32_t ppm)
{
    int32_t c = (ppm >= 0 ? ppm + 50 : ppm - 50) / 100;   /* centesimas de %, redondeado */
    uint32_t a = (c < 0) ? (uint32_t)(-c) : (uint32_t)c;

    printf("%+6d ppm = %c%u.%02u %%", (int)ppm, (c < 0) ? '-' : '+',
           (unsigned)(a / 100), (unsigned)(a % 100));
}

/*********************************************************************
 * @fn      imprimir_error
 *
 * @brief   Imprime cuanto se aleja una frecuencia de 8 MHz (ppm y %).
 *
 * @return  none
 */
void imprimir_error(uint32_t hz)
{
    imprimir_ppm(ppm_de(hz, HSI_VALUE));
}

/*********************************************************************
 * @fn      trim_ir_a
 *
 * @brief   Paso 4a: lleva HSITRIM al valor pedido de a un paso, con 2 ms de
 *          pausa entre pasos. Es una precaucion (el manual no la exige) para
 *          que el PLL, que multiplica este mismo HSI, siga el cambio sin
 *          saltos grandes. RCC_AdjustHSICalibrationValue() escribe
 *          RCC_CTLR[7:3] sin tocar el resto del registro (ch32v20x_rcc.c).
 *
 * @return  none
 */
void trim_ir_a(uint8_t destino)
{
    while(trim_actual != destino)
    {
        trim_actual = (destino > trim_actual) ? trim_actual + 1 : trim_actual - 1;
        RCC_AdjustHSICalibrationValue(trim_actual);
        Delay_Ms(2);
    }
}

/*********************************************************************
 * @fn      uart_vaciar
 *
 * @brief   Espera a que salga el ultimo bit por la UART (bandera TC) antes
 *          de mover la perilla: si no, el final del texto saldria con otra
 *          velocidad.
 *
 * @return  none
 */
void uart_vaciar(void)
{
    while(USART_GetFlagStatus(USART1, USART_FLAG_TC) == RESET)
    {
    }
}

/*********************************************************************
 * @fn      medir_n
 *
 * @brief   Descarta la ventana en curso (puede venir de antes de un cambio)
 *          y suma las n siguientes.
 *
 * @return  tics de la regla en n ventanas
 */
uint32_t medir_n(int n)
{
    uint32_t suma = 0;

    esperar_ventana();
    while(n-- > 0)
    {
        suma += esperar_ventana();
    }
    return suma;
}

/*********************************************************************
 * @fn      hse_encender
 *
 * @brief   Enciende (esperando HSERDY) o apaga el cristal. El reloj del
 *          sistema no depende de el: sale del HSI.
 *
 * @return  none
 */
void hse_encender(int si)
{
    RCC_HSEConfig(si ? RCC_HSE_ON : RCC_HSE_OFF);
    if(si)
    {
        esperar_flag(RCC_FLAG_HSERDY);
    }
}

/*********************************************************************
 * @fn      corrimiento_ppm
 *
 * @brief   Cuanto se acelera el HSI en la medicion del medio (b) respecto
 *          del promedio de las de los extremos (a y c). Si el HSI va mas
 *          rapido, la ventana dura menos y la regla cuenta menos tics. Usar
 *          el promedio de a y c cancela una deriva lenta y pareja de la regla.
 *
 * @return  (a + c - 2b) / 2b en ppm (positivo: el HSI se acelero)
 */
int32_t corrimiento_ppm(uint32_t a, uint32_t b, uint32_t c)
{
    return (int32_t)(((int64_t)a + c - 2 * (int64_t)b) * 1000000 / (2 * (int64_t)b));
}

/*********************************************************************
 * @fn      e6a_lsi
 *
 * @brief   Paso 6a: regla = LSI. HSE apagado, encendido y apagado en cada
 *          trim de TRIM_DESDE a TRIM_HASTA. Imprime la tabla al final.
 *
 * @return  none
 */
void e6a_lsi(void)
{
    uint32_t a[TRIM_HASTA - TRIM_DESDE + 1], b[TRIM_HASTA - TRIM_DESDE + 1],
             c[TRIM_HASTA - TRIM_DESDE + 1];
    uint8_t t;
    int i;

    printf("\r\n== Paso 6a: el HSE cambia al HSI? (regla: LSI, %u s por medicion) ==\r\n",
           VENTANAS_LSI * VENTANA_MS / 1000);
    printf("Midiendo unos %u s; la tabla sale al final.\r\n",
           (TRIM_HASTA - TRIM_DESDE + 1) * 3 * (VENTANAS_LSI + 1) * VENTANA_MS / 1000);
    uart_vaciar();
    for(t = TRIM_DESDE, i = 0; t <= TRIM_HASTA; t++, i++)
    {
        trim_ir_a(t);
        hse_encender(0);
        a[i] = medir_n(VENTANAS_LSI);
        hse_encender(1);
        b[i] = medir_n(VENTANAS_LSI);
        hse_encender(0);
        c[i] = medir_n(VENTANAS_LSI);
    }
    printf("trim  tics LSI: HSE off   HSE on   HSE off   HSI con el HSE encendido\r\n");
    for(t = TRIM_DESDE, i = 0; t <= TRIM_HASTA; t++, i++)
    {
        printf(" %2u             %7u  %7u  %7u   ", t, (unsigned)a[i], (unsigned)b[i], (unsigned)c[i]);
        imprimir_ppm(corrimiento_ppm(a[i], b[i], c[i]));
        printf("\r\n");
    }
}

/*********************************************************************
 * @fn      e6b_fase
 *
 * @brief   Paso 6b: regla = HSE. En los trims 17, 18 y 19 suma
 *          VENTANAS_FASE ventanas y cuenta cuantas veces dos ventanas
 *          seguidas dan lo mismo. Enganchado: total = esperado (desvio 0) y
 *          las ventanas alternan 7812/7813 sin repetirse.
 *
 * @return  none
 */
void e6b_fase(void)
{
    uint32_t esperado = (uint32_t)VENTANAS_FASE * TICS_POR_SEGUNDO * VENTANA_MS / 1000;
    uint32_t total[3], tics, anterior;
    int repetidas[3], k, i;

    printf("\r\n== Paso 6b: prueba de fase contra el HSE (%u s por trim) ==\r\n",
           VENTANAS_FASE * VENTANA_MS / 1000);
    printf("Midiendo unos %u s; la tabla sale al final.\r\n",
           3 * (VENTANAS_FASE + 1) * VENTANA_MS / 1000);
    uart_vaciar();
    for(i = 0; i < 3; i++)
    {
        trim_ir_a((uint8_t)(17 + i));
        esperar_ventana();                /* ventana del cambio: se descarta */
        anterior = esperar_ventana();
        total[i] = anterior;
        repetidas[i] = 0;
        for(k = 1; k < VENTANAS_FASE; k++)
        {
            tics = esperar_ventana();
            if(tics == anterior)
            {
                repetidas[i]++;
            }
            anterior = tics;
            total[i] += tics;
        }
    }
    printf("trim  tics totales  esperado  desvio [tics]  f_HSI - 8 MHz            ventanas repetidas\r\n");
    for(i = 0; i < 3; i++)
    {
        printf(" %2d     %7u     %7u     %+6d       ", 17 + i, (unsigned)total[i],
               (unsigned)esperado, (int)total[i] - (int)esperado);
        imprimir_ppm((int32_t)(((int64_t)esperado - total[i]) * 1000000 / total[i]));
        printf("      %d\r\n", repetidas[i]);
    }
}

/*********************************************************************
 * @fn      mco_hsi
 *
 * @brief   Saca el HSI por PA8 (MCO[3:0] = 0101) o deja la salida apagada.
 *          PA8 queda en modo alternativo push-pull [RM pag. 39 y 43].
 *
 * @return  none
 */
void mco_hsi(int si)
{
    GPIO_InitTypeDef gpio = {0};

    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);
    gpio.GPIO_Pin = GPIO_Pin_8;
    gpio.GPIO_Speed = GPIO_Speed_50MHz;
    gpio.GPIO_Mode = GPIO_Mode_AF_PP;
    GPIO_Init(GPIOA, &gpio);
    RCC_MCOConfig(si ? RCC_MCO_HSI : RCC_MCO_NoClock);
}

/*********************************************************************
 * @fn      e6c_mco
 *
 * @brief   Paso 6c: regla = HSE, trim de fabrica. MCO apagado, encendido y
 *          apagado: el corrimiento dice si sacar el HSI por PA8 lo cambia.
 *
 * @return  none
 */
void e6c_mco(void)
{
    uint32_t a, b, c;

    printf("\r\n== Paso 6c: la salida MCO = HSI cambia al HSI? (regla: HSE, trim %u) ==\r\n",
           TRIM_FABRICA);
    uart_vaciar();
    trim_ir_a(TRIM_FABRICA);
    mco_hsi(0);
    a = medir_n(VENTANAS_MCO);
    mco_hsi(1);
    b = medir_n(VENTANAS_MCO);
    mco_hsi(0);
    c = medir_n(VENTANAS_MCO);
    printf("tics HSE: MCO off %u, MCO on %u, MCO off %u\r\n", (unsigned)a, (unsigned)b, (unsigned)c);
    printf("f_HSI con MCO apagado: %u Hz (", (unsigned)hsi_hz((a + c) / 2, VENTANAS_MCO * VENTANA_MS));
    imprimir_error(hsi_hz((a + c) / 2, VENTANAS_MCO * VENTANA_MS));
    printf(")\r\nHSI con el MCO encendido: ");
    imprimir_ppm(corrimiento_ppm(a, b, c));
    printf("\r\n");
}

/*********************************************************************
 * @fn      main
 *
 * @brief   Main program.
 *
 * @return  none
 */
int main(void)
{
    int arranque;

    /* Igual que en la plantilla (explicado en CLK_CH32V203K8T_v1a/User/main.c) */
    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);
    SystemCoreClockUpdate();
    Delay_Init();
    USART_Printf_Init(115200);
    printf("SystemClk:%d\r\n", SystemCoreClock);
    printf( "ChipID:%08x\r\n", DBGMCU_GetCHIPID() );
    printf("This is printf example\r\n");
    trim_actual = (uint8_t)((RCC->CTLR & RCC_HSITRIM) >> 3);

    /* Paso 6a: la regla es el LSI */
    arranque = rtc_init(RCC_RTCCLKSource_LSI);
    if(arranque < 0)
    {
        printf("ERROR: el LSI no arranco.\r\n");
        while(1)
        {
        }
    }
    printf("\r\nRegla LSI encendida (listo en ~%d ms)\r\n", arranque);
    imprimir_bdctlr();
    tim1_ventana_init();
    e6a_lsi();

    /* Paso 6b: la regla vuelve a ser el cristal (otro BDRST) */
    uart_vaciar();
    arranque = rtc_init(RCC_RTCCLKSource_HSE_Div128);
    esperar_ventana();                    /* la ventana del cambio de regla */
    esperar_ventana();                    /* y una mas, por las dudas      */
    printf("\r\nRegla HSE encendida (listo en ~%d ms)\r\n", arranque);
    imprimir_bdctlr();
    e6b_fase();

    /* Paso 6c: la salida MCO */
    e6c_mco();

    /* Fin: trim de fabrica y MCO apagado */
    uart_vaciar();
    trim_ir_a(TRIM_FABRICA);
    printf("\r\n== Fin del paso 6 (HSITRIM = %u, MCO apagado) ==\r\n", trim_actual);
    while(1)
    {
    }
}
