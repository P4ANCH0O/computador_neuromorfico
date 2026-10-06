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
 *Etapa 1 de NEU (guia: firmware/manual/NEU_projects/GUIA.md): el spike.
 *Version de referencia de Claude. El reloj del sistema va desde el HSI
 *(User/system_ch32v20x.c, l. 25 y 32), como en todas las versiones NEU.
 *
 *Montaje: un jumper de PA5 a PA6 en el header P1.
 *  PA5 = salida, el "axon": main() emite un pulso corto cada PERIODO_MS.
 *  PA6 = entrada, la "dendrita": EXTI6 interrumpe con cada flanco, y
 *        EXTI9_5_IRQHandler() cuenta los spikes recibidos.
 *  PA0 = LED1 (jumper del blink): cambia de estado con cada spike recibido.
 */

/* debug.h trae printf por la UART y Delay_Ms/Delay_Us. A traves de
 * ch32v20x.h trae tambien todos los registros y mascaras del chip. */
#include "debug.h"

/* Global typedef */

/* Global define */

/* Las perillas de la etapa 1 (GUIA.md, partes 1b y 1c). Se cambia una,
 * se compila y se flashea, y se compara recibidos con emitidos. */
#define ANCHO_US     10                    /* 1b: 100, 10, 1, o 0 = sin Delay_Us (el pulso mas corto) */
#define ENTRADA_PA6  GPIO_Mode_IPD         /* 1c: GPIO_Mode_IPD (pull-down) o GPIO_Mode_IN_FLOATING   */
#define FLANCO       EXTI_Trigger_Rising   /* 1c: EXTI_Trigger_Rising o EXTI_Trigger_Rising_Falling   */
#define PERIODO_MS   1000                  /* un spike por segundo */

/* Global Variable */

/* La escribe la interrupcion y la lee main(): por eso 'volatile' (CLK v3) */
volatile uint32_t recibidos = 0;

/* Atributo propio de WCH para rutinas de interrupcion (igual que en CLK v3) */
void EXTI9_5_IRQHandler(void) __attribute__((interrupt("WCH-Interrupt-fast")));

/*********************************************************************
 * @fn      EXTI9_5_IRQHandler
 *
 * @brief   Etapa 1a: llego un spike por PA6. El nombre tiene que ser
 *          exactamente el de la tabla de vectores
 *          (Startup/startup_ch32v20x_D6.S, l. 64). Las lineas EXTI 5 a 9
 *          comparten esta interrupcion, asi que primero se pregunta si fue
 *          la linea 6.
 *
 * @return  none
 */
void EXTI9_5_IRQHandler(void)
{
    if(EXTI_GetITStatus(EXTI_Line6) != RESET)   /* EXTI_INTFR, bit 6 [RM pag. 103] */
    {
        recibidos++;
        EXTI_ClearITPendingBit(EXTI_Line6);    /* el flag se borra escribiendo un 1 */
    }
}

/*********************************************************************
 * @fn      spike_init
 *
 * @brief   Etapa 1a: configura el axon (PA5), la dendrita (PA6 con EXTI6)
 *          y el LED (PA0). Las paginas del manual estan en GUIA.md.
 *
 * @return  none
 */
void spike_init(void)
{
    GPIO_InitTypeDef gpio = {0};
    EXTI_InitTypeDef exti = {0};
    NVIC_InitTypeDef nvic = {0};

    /* 1) Reloj para GPIOA y AFIO (RCC_APB2PCENR [RM pag. 53]). AFIO hace
     *    falta porque ahi esta AFIO_EXTICR2, que conecta EXTI6 al puerto A */
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA | RCC_APB2Periph_AFIO, ENABLE);

    /* 2) PA5 (axon) y PA0 (LED): salidas push-pull, empezando en 0 */
    gpio.GPIO_Pin = GPIO_Pin_5 | GPIO_Pin_0;
    gpio.GPIO_Mode = GPIO_Mode_Out_PP;
    gpio.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOA, &gpio);
    GPIO_ResetBits(GPIOA, GPIO_Pin_5 | GPIO_Pin_0);

    /* 3) PA6 (dendrita): entrada. Con pull-down, un cable suelto lee 0 */
    gpio.GPIO_Pin = GPIO_Pin_6;
    gpio.GPIO_Mode = ENTRADA_PA6;
    GPIO_Init(GPIOA, &gpio);

    /* 4) EXTI6 <- puerto A (AFIO_EXTICR2.EXTI6 = 0000 [RM pag. 156]) y
     *    la linea 6 como interrupcion por flanco [RM pag. 101-102] */
    GPIO_EXTILineConfig(GPIO_PortSourceGPIOA, GPIO_PinSource6);
    exti.EXTI_Line = EXTI_Line6;
    exti.EXTI_Mode = EXTI_Mode_Interrupt;
    exti.EXTI_Trigger = FLANCO;
    exti.EXTI_LineCmd = ENABLE;
    EXTI_Init(&exti);

    /* 5) Borrar el flag antes de habilitar, como el UIF del CLK v3 */
    EXTI_ClearITPendingBit(EXTI_Line6);

    /* 6) PFIC: habilita la interrupcion EXTI9_5 (n.o 39 [RM pag. 88-89]) */
    nvic.NVIC_IRQChannel = EXTI9_5_IRQn;
    nvic.NVIC_IRQChannelPreemptionPriority = 1;
    nvic.NVIC_IRQChannelSubPriority = 1;
    nvic.NVIC_IRQChannelCmd = ENABLE;
    NVIC_Init(&nvic);
}

/*********************************************************************
 * @fn      imprimir_config
 *
 * @brief   Imprime los registros que dejo spike_init(), campo por campo,
 *          con la tecnica del CLK v1a: (registro & MASCARA) >> posicion.
 *          Cada pin ocupa 4 bits de GPIOA_CFGLR [RM pag. 145]:
 *            MODE: 0 = entrada, 3 = salida a 50 MHz
 *            CNF con MODE = 0: 1 = flotante, 2 = con pull (OUTDR elige: 0 = down)
 *            CNF con MODE > 0: 0 = push-pull
 *
 * @return  none
 */
void imprimir_config(void)
{
    uint32_t cfglr = GPIOA->CFGLR;
    uint32_t outdr = GPIOA->OUTDR;
    uint32_t exticr2 = AFIO->EXTICR[1];   /* EXTICR[0] es AFIO_EXTICR1 */

    printf("GPIOA_CFGLR = 0x%08x\r\n", (unsigned)cfglr);
    printf("  PA5: MODE=%u CNF=%u   (3 0 = salida push-pull)\r\n",
           (unsigned)((cfglr & GPIO_CFGLR_MODE5) >> 20),   /* bits 21..20 */
           (unsigned)((cfglr & GPIO_CFGLR_CNF5) >> 22));   /* bits 23..22 */
    printf("  PA6: MODE=%u CNF=%u   (0 2 = entrada con pull, 0 1 = flotante)\r\n",
           (unsigned)((cfglr & GPIO_CFGLR_MODE6) >> 24),   /* bits 25..24 */
           (unsigned)((cfglr & GPIO_CFGLR_CNF6) >> 26));   /* bits 27..26 */
    printf("GPIOA_OUTDR.ODR6 = %u   (con pull: 0 = pull-down, 1 = pull-up)\r\n",
           (unsigned)((outdr & GPIO_OUTDR_ODR6) >> 6));
    printf("AFIO_EXTICR2.EXTI6 = %u   (0 = puerto A)\r\n",
           (unsigned)((exticr2 & AFIO_EXTICR2_EXTI6) >> 8)); /* bits 11..8 */
    printf("EXTI linea 6: INTENR=%u RTENR=%u FTENR=%u   (interrupcion, flanco de subida, de bajada)\r\n",
           (unsigned)((EXTI->INTENR & EXTI_INTENR_MR6) >> 6),
           (unsigned)((EXTI->RTENR & EXTI_RTENR_TR6) >> 6),
           (unsigned)((EXTI->FTENR & EXTI_FTENR_TR6) >> 6));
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
    uint32_t emitidos = 0;
    uint32_t r;

    /* Igual que en la plantilla (explicado en CLK_CH32V203K8T_v1a/User/main.c) */
    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);
    SystemCoreClockUpdate();
    Delay_Init();
    USART_Printf_Init(115200);
    printf("SystemClk:%d\r\n", SystemCoreClock);
    printf( "ChipID:%08x\r\n", DBGMCU_GetCHIPID() );
    printf("This is printf example\r\n");

    spike_init();
    printf("\r\n== NEU etapa 1: spike por PA5, recibido por PA6 (EXTI6) ==\r\n");
    printf("Pulso de %u us (0 = sin Delay_Us), uno cada %u ms\r\n",
           (unsigned)ANCHO_US, (unsigned)PERIODO_MS);
    imprimir_config();
    printf("emitidos  recibidos\r\n");

    while(1)
    {
        /* El spike: un pulso corto por PA5 */
        GPIO_SetBits(GPIOA, GPIO_Pin_5);
#if ANCHO_US > 0
        Delay_Us(ANCHO_US);
#endif
        GPIO_ResetBits(GPIOA, GPIO_Pin_5);
        emitidos++;

        /* Se espera antes de leer el contador: asi la interrupcion ya conto
         * este spike, incluso con el pulso mas corto */
        Delay_Ms(PERIODO_MS);
        r = recibidos;

        /* LED1 (PA0): cambia de estado con cada spike recibido */
        GPIO_WriteBit(GPIOA, GPIO_Pin_0, (r & 1) ? Bit_SET : Bit_RESET);

        printf("%8u  %9u\r\n", (unsigned)emitidos, (unsigned)r);
    }
}
