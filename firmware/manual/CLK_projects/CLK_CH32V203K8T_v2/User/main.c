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
 *Paso 2 (guia: README.md de CLK_CH32V203K8T_v1a): la regla.
 *El sistema corre desde el HSI (User/system_ch32v20x.c, l. 25 y 32, igual que
 *el 1b). El RTC cuenta el cristal dividido (HSE/512 = 15 625 Hz) y se usa como
 *regla para medir cuanto dura de verdad Delay_Ms(1000), que corre con el HSI:
 *
 *    f_HSI = 8 MHz x 15 625 / tics contados      (1 tic = 64 ppm)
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
/* Duracion de cada medicion, en ms "segun el HSI" */
#define MEDIR_MS         1000
/* Cuanto se espera, como maximo, a que arranque el cristal */
#define HSE_TIMEOUT_MS   500

/* Global Variable */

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
 * @fn      main
 *
 * @brief   Main program.
 *
 * @return  none
 */
int main(void)
{
    int arranque;
    uint32_t t0, t1, tics, hz;
    uint32_t n = 0;          /* mediciones hechas                       */
    uint32_t suma = 0;       /* tics acumulados de todas las mediciones */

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

    /* Paso 2b: medir */
    printf("\r\n== Paso 2b: tics del RTC durante Delay_Ms(%u) ==\r\n", MEDIR_MS);
    printf("Si el HSI fuera exacto: %u tics\r\n",
           (unsigned)(TICS_POR_SEGUNDO * MEDIR_MS / 1000));
    printf("  n   tics  f_HSI [Hz]  error                 | promedio de n mediciones\r\n");
    while(1)
    {
        /* El contador se lee justo antes y justo despues del retardo, asi el
         * tiempo del printf no entra en la medicion */
        t0 = RTC_GetCounter();
        Delay_Ms(MEDIR_MS);
        t1 = RTC_GetCounter();

        tics = t1 - t0;    /* resta sin signo: sirve aunque el contador de la vuelta */
        n++;
        suma += tics;

        hz = hsi_hz(tics, MEDIR_MS);
        printf("%3u  %5u  %8u  ", (unsigned)n, (unsigned)tics, (unsigned)hz);
        imprimir_error(hz);

        /* El promedio mejora la resolucion: 64 ppm / n */
        hz = hsi_hz(suma, n * MEDIR_MS);
        printf("  | %8u  ", (unsigned)hz);
        imprimir_error(hz);
        printf("\r\n");
    }
}
