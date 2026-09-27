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
 */

#include "debug.h"
// debug.h es una librer赤a propia de WCH que incluye, entre otras cosas,
// las funciones para inicializar USART como salida de printf (USART_Printf_Init),
// y Delay_Init/Delay_Ms para generar pausas. Tambi谷n arrastra ch32v20x.h,
// que trae las definiciones de todos los perif谷ricos (GPIO, RCC, USART, etc.)

/* Global typedef */

/* Global define */

/* Global Variable */

void GPIO_Config(void)
{
    // Estructura que vamos a llenar con la configuraci車n deseada para los pines
    GPIO_InitTypeDef GPIO_InitStructure = {0};

    // Antes de tocar cualquier registro de un perif谷rico, hay que habilitarle
    // el reloj (clock gating) - sin esto, el GPIOA ni siquiera responde
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);

    // Elegimos qu谷 pines vamos a configurar: PA0 y PA1 (donde est芍n tus LEDs)
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_0 | GPIO_Pin_1;

    // Velocidad m芍xima de conmutaci車n del pin (no es cr赤tico para un LED,
    // pero hay que setear alg迆n valor)
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;

    // Modo "Output Push-Pull": el pin puede tanto entregar 3.3V (High)
    // como conectar a GND (Low) activamente - es lo normal para manejar un LED
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;

    // Reci谷n ac芍 se aplica la configuraci車n de verdad sobre el hardware,
    // usando lo que cargamos en la estructura
    GPIO_Init(GPIOA, &GPIO_InitStructure);
}

int main(void)
{
    // Configura c車mo se priorizan las interrupciones si hubiera varias
    // pidiendo atenci車n al mismo tiempo (no lo usamos ac芍, pero es
    // obligatorio dejarlo seteado al arrancar)
    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);

    // Recalcula la variable global SystemCoreClock seg迆n la configuraci車n
    // real del reloj del chip (importante para que Delay_Ms cuente bien el tiempo)
    SystemCoreClockUpdate();

    // Inicializa el sistema de delays (Delay_Ms, Delay_Us) basado en el
    // valor de SystemCoreClock que acabamos de actualizar
    Delay_Init();

    // Prende el reloj del USART1 y configura PA9 como TX autom芍ticamente,
    // dejando disponible la funci車n printf() para mandar texto por ese pin
    // a 115200 baudios
    USART_Printf_Init(115200);

    // Llama a nuestra funci車n de arriba para dejar PA0 y PA1 como salidas
    GPIO_Config();

    // Bucle infinito: en un microcontrolador nunca "termina" el programa,
    // siempre queda repitiendo esta l車gica
    while(1)
    {
        // Prende PA0 (LED1)
        GPIO_SetBits(GPIOA, GPIO_Pin_0);
        // Apaga PA1 (LED2) al mismo tiempo
        GPIO_ResetBits(GPIOA, GPIO_Pin_1);
        // Manda un mensaje por PA9 (USART1 TX) avisando el estado actual
        printf("LED1 ON, LED2 OFF\r\n");
        // Espera 500ms antes de seguir, sin usar la CPU para nada m芍s
        Delay_Ms(500);

        // Ahora invertimos: apaga PA0 (LED1)
        GPIO_ResetBits(GPIOA, GPIO_Pin_0);
        // Prende PA1 (LED2)
        GPIO_SetBits(GPIOA, GPIO_Pin_1);
        // Mandamos otro mensaje avisando el nuevo estado
        printf("LED1 OFF, LED2 ON\r\n");
        // Esperamos otros 500ms antes de volver a repetir el ciclo
        Delay_Ms(500);
    }
}