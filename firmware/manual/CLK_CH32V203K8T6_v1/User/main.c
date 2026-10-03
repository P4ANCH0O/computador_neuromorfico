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
 *Paso 1a (guia: README.md del proyecto): imprime los registros del reloj
 *con la configuracion de la plantilla (SYSCLK = HSE x 12 = 96 MHz).
 */

#include "debug.h"

/* Global typedef */

/* Global define */

/* Global Variable */

/*********************************************************************
 * @fn      imprimir_registros_reloj
 *
 * @brief   Paso 1: imprime RCC_CTLR, RCC_CFGR0 y EXTEN_CTR, primero el
 *          valor crudo (hex) y despues cada campo por separado.
 *          Cada campo se extrae con (registro & MASCARA) >> posicion,
 *          donde posicion es el bit mas bajo del campo. Las mascaras
 *          estan en Peripheral/inc/ch32v20x.h.
 *
 * @return  none
 */
void imprimir_registros_reloj(void)
{
    /* Se leen una sola vez, para que todos los campos sean del mismo instante */
    uint32_t ctlr = RCC->CTLR;
    uint32_t cfgr0 = RCC->CFGR0;
    uint32_t exten = EXTEN->EXTEN_CTR;

    printf("\r\n== Paso 1: registros del reloj ==\r\n");

    /* RCC_CTLR: encendido (ON) y listo (RDY) de cada oscilador [RM pag. 41-42] */
    printf("RCC_CTLR  = 0x%08x\r\n", (unsigned)ctlr);
    printf("  HSION=%u HSIRDY=%u HSITRIM=%u HSICAL=%u\r\n",
           (unsigned)((ctlr & RCC_HSION) >> 0),
           (unsigned)((ctlr & RCC_HSIRDY) >> 1),
           (unsigned)((ctlr & RCC_HSITRIM) >> 3),
           (unsigned)((ctlr & RCC_HSICAL) >> 8));
    printf("  HSEON=%u HSERDY=%u PLLON=%u PLLRDY=%u\r\n",
           (unsigned)((ctlr & RCC_HSEON) >> 16),
           (unsigned)((ctlr & RCC_HSERDY) >> 17),
           (unsigned)((ctlr & RCC_PLLON) >> 24),
           (unsigned)((ctlr & RCC_PLLRDY) >> 25));

    /* RCC_CFGR0: quien maneja el sistema y como se arma el PLL [RM pag. 43-45].
     * PLLMUL se imprime como el numero del campo: la tabla de la pag. 44
     * dice a que multiplicador corresponde. */
    printf("RCC_CFGR0 = 0x%08x\r\n", (unsigned)cfgr0);
    printf("  SWS=%u (0=HSI 1=HSE 2=PLL)  PLLSRC=%u (0=HSI 1=HSE)  PLLMUL=%u (campo)\r\n",
           (unsigned)((cfgr0 & RCC_SWS) >> 2),
           (unsigned)((cfgr0 & RCC_PLLSRC) >> 16),
           (unsigned)((cfgr0 & RCC_PLLMULL) >> 18));

    /* EXTEN_CTR.HSIPRE: 1 = el HSI entra al PLL sin dividir por 2 [RM pag. 618-619] */
    printf("EXTEN_CTR.HSIPRE=%u\r\n", (unsigned)((exten & EXTEN_PLL_HSI_PRE) >> 4));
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
    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);
    SystemCoreClockUpdate();
    Delay_Init();
    USART_Printf_Init(115200);
    printf("SystemClk:%d\r\n", SystemCoreClock);
    printf( "ChipID:%08x\r\n", DBGMCU_GetCHIPID() );
    printf("This is printf example\r\n");

    imprimir_registros_reloj();

    while(1)
    {
    }
}
