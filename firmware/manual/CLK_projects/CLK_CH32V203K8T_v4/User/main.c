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
 *Paso 4 (guia: README.md de CLK_CH32V203K8T_v1a): barrido de HSITRIM.
 *La regla es la del paso 3: TIM1 abre ventanas de 500 ms "segun el HSI" y el
 *RTC (cristal, HSE/512) cuenta los tics de cada ventana. Ahora se gira la
 *perilla HSITRIM (RCC_CTLR[7:3], se suma a HSICAL) de 0 a 31 y se mide la
 *frecuencia del HSI en cada posicion. Al final se imprime la tabla y el
 *sistema queda en el trim mas cercano a 8 MHz, midiendo.
 *
 *    f_HSI = 8 MHz x 7812,5 / tics por ventana      (1 tic = 128 ppm)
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
/* Ventanas completas que se suman en cada posicion del trim (2 x 500 ms) */
#define VENTANAS_TRIM    2
/* Cuanto se espera, como maximo, a que arranque el cristal */
#define HSE_TIMEOUT_MS   500

/* Global Variable */

/* Las escribe la interrupcion de TIM1 y las lee main(). 'volatile' obliga al
 * compilador a leerlas de memoria cada vez: si no, en el while de
 * esperar_ventana() podria quedarse con una copia vieja en un registro. */
volatile uint32_t rtc_anterior = 0;   /* lectura del RTC al final de la ventana anterior */
volatile uint32_t tics_ventana = 0;   /* tics del RTC en la ultima ventana completa     */
volatile uint32_t ventanas = 0;       /* ventanas terminadas                            */

/* Paso 4: posicion actual de la perilla y resultados del barrido */
uint8_t trim_actual = TRIM_FABRICA;
uint32_t tics_trim[TRIM_MAX + 1];     /* tics del RTC en VENTANAS_TRIM ventanas */
uint32_t hz_trim[TRIM_MAX + 1];       /* f_HSI calculada para cada trim         */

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
 * @brief   Paso 2a: enciende la regla. El RTC queda contando HSE/512 =
 *          15 625 tics por segundo, con prescaler 0. El reloj del sistema
 *          no cambia: sigue en el PLL alimentado por el HSI.
 *
 * @return  ms que tardo el cristal en arrancar, o -1 si no arranco
 */
int rtc_init(void)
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

    /* 4) Enciende el cristal (HSEON) sin usarlo como reloj del sistema y
     *    espera HSERDY. SW sigue apuntando al PLL, que sigue tomando el HSI. */
    RCC_HSEConfig(RCC_HSE_ON);
    t = esperar_flag(RCC_FLAG_HSERDY);
    if(t < 0)
    {
        return -1;
    }

    /* 5) RTCSEL = 11: el RTC cuenta el HSE dividido. La constante se llama
     *    Div128, pero en este chip divide por 512 (ver RTC_DIV) */
    RCC_RTCCLKConfig(RCC_RTCCLKSource_HSE_Div128);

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
 * @fn      imprimir_error
 *
 * @brief   Imprime cuanto se aleja una frecuencia de 8 MHz, en ppm y en
 *          porcentaje con 2 decimales: "-5000 ppm = -0.50 %".
 *          Solo usa enteros: con --specs=nano.specs, printf no imprime float.
 *
 * @return  none
 */
void imprimir_error(uint32_t hz)
{
    int32_t ppm = (int32_t)(((int64_t)hz - HSI_VALUE) * 1000000 / HSI_VALUE);
    int32_t c = (ppm >= 0 ? ppm + 50 : ppm - 50) / 100;   /* centesimas de %, redondeado */
    uint32_t a = (c < 0) ? (uint32_t)(-c) : (uint32_t)c;

    printf("%+6d ppm = %c%u.%02u %%", (int)ppm, (c < 0) ? '-' : '+',
           (unsigned)(a / 100), (unsigned)(a % 100));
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
 * @fn      barrido_trim
 *
 * @brief   Paso 4b: mide f_HSI para HSITRIM = 0 ... 31. En cada posicion
 *          descarta la ventana en curso (empezo antes del cambio) y suma
 *          VENTANAS_TRIM ventanas completas. No imprime nada mientras mide.
 *
 * @return  none
 */
void barrido_trim(void)
{
    uint8_t t;
    int k;

    for(t = 0; t <= TRIM_MAX; t++)
    {
        trim_ir_a(t);
        esperar_ventana();                 /* ventana mezclada: se descarta */
        tics_trim[t] = 0;
        for(k = 0; k < VENTANAS_TRIM; k++)
        {
            tics_trim[t] += esperar_ventana();
        }
        hz_trim[t] = hsi_hz(tics_trim[t], VENTANAS_TRIM * VENTANA_MS);
    }
}

/*********************************************************************
 * @fn      imprimir_tabla
 *
 * @brief   Paso 4c: una fila por trim, con el paso en Hz respecto del trim
 *          anterior. Marca el de fabrica y el mas cercano a 8 MHz.
 *
 * @return  el trim mas cercano a 8 MHz
 */
uint8_t imprimir_tabla(void)
{
    uint8_t t, mejor = TRIM_FABRICA;
    int32_t d, d_mejor = 0x7FFFFFFF;

    for(t = 0; t <= TRIM_MAX; t++)       /* el mas cercano a 8 MHz */
    {
        d = (int32_t)hz_trim[t] - HSI_VALUE;
        d = (d < 0) ? -d : d;
        if(d < d_mejor)
        {
            d_mejor = d;
            mejor = t;
        }
    }

    printf("trim  tics(%ux)  f_HSI [Hz]  error                 paso [Hz]\r\n", VENTANAS_TRIM);
    for(t = 0; t <= TRIM_MAX; t++)
    {
        printf(" %2u   %6u    %8u  ", t, (unsigned)tics_trim[t], (unsigned)hz_trim[t]);
        imprimir_error(hz_trim[t]);
        if(t > 0)
        {
            printf("  %+6d", (int)hz_trim[t] - (int)hz_trim[t - 1]);
        }
        else
        {
            printf("       -");
        }
        if(t == TRIM_FABRICA)
        {
            printf("  <- fabrica");
        }
        if(t == mejor)
        {
            printf("  <- mas cerca de 8 MHz");
        }
        printf("\r\n");
    }
    printf("Paso promedio: %d Hz\r\n", ((int)hz_trim[TRIM_MAX] - (int)hz_trim[0]) / TRIM_MAX);
    return mejor;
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
    uint32_t tics, hz;
    uint8_t mejor;
    uint32_t n = 0;          /* ventanas medidas                         */
    uint32_t suma = 0;       /* tics acumulados de todas las ventanas    */

    /* Igual que en la plantilla (explicado en CLK_CH32V203K8T_v1a/User/main.c) */
    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);
    SystemCoreClockUpdate();
    Delay_Init();
    USART_Printf_Init(115200);
    printf("SystemClk:%d\r\n", SystemCoreClock);
    printf( "ChipID:%08x\r\n", DBGMCU_GetCHIPID() );
    printf("This is printf example\r\n");

    /* Antes de la regla: reloj del sistema desde el HSI y cristal apagado */
    printf("\r\n== Antes de la regla ==\r\n");
    imprimir_registros_reloj();

    /* Paso 2a: encender la regla */
    arranque = rtc_init();
    if(arranque < 0)
    {
        printf("ERROR: el cristal (HSE) no arranco; no hay regla.\r\n");
        while(1)
        {
        }
    }
    printf("\r\n== Paso 2a: regla encendida (cristal listo en ~%d ms) ==\r\n", arranque);
    imprimir_registros_reloj();
    imprimir_bdctlr();

    /* Paso 3: ventanas de TIM1 */
    tim1_ventana_init();
    printf("\r\n== Paso 3: tics del RTC por ventana de TIM1 ==\r\n");
    printf("TIM1: PSC = %u, ATRLR = %u -> ventanas de %u tics de 100 us = %u ms\r\n",
           (unsigned)TIM1->PSC, (unsigned)TIM1->ATRLR, (unsigned)TIM1->ATRLR + 1, VENTANA_MS);
    printf("Si el HSI fuera exacto: %u.%u tics por ventana\r\n",
           (unsigned)(TICS_POR_SEGUNDO * VENTANA_MS * 2 / 1000 / 2),
           (unsigned)((TICS_POR_SEGUNDO * VENTANA_MS * 2 / 1000) % 2) * 5);

    /* Paso 4: barrido de HSITRIM. La posicion inicial se lee del registro */
    trim_actual = (uint8_t)((RCC->CTLR & RCC_HSITRIM) >> 3);
    printf("\r\n== Paso 4: barrido de HSITRIM 0..31 (HSICAL = %u) ==\r\n",
           (unsigned)((RCC->CTLR & RCC_HSICAL) >> 8));
    printf("Midiendo unos 50 s; la tabla sale al final.\r\n");
    uart_vaciar();
    barrido_trim();
    trim_ir_a(TRIM_FABRICA);              /* imprimir con el trim de fabrica */
    mejor = imprimir_tabla();

    /* Paso 4c: la perilla queda en el trim mas cercano a 8 MHz */
    uart_vaciar();
    trim_ir_a(mejor);
    esperar_ventana();                    /* ventana del cambio: se descarta */
    printf("\r\n== Monitor con HSITRIM = %u ==\r\n", mejor);
    printf("  n   tics  f_HSI [Hz]  error                 | promedio de n ventanas\r\n");
    while(1)
    {
        tics = esperar_ventana();
        n++;
        suma += tics;

        hz = hsi_hz(tics, VENTANA_MS);
        printf("%3u  %5u  %8u  ", (unsigned)n, (unsigned)tics, (unsigned)hz);
        imprimir_error(hz);

        /* El promedio mejora la resolucion: 128 ppm / n */
        hz = hsi_hz(suma, n * VENTANA_MS);
        printf("  | %8u  ", (unsigned)hz);
        imprimir_error(hz);
        printf("\r\n");
    }
}
