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
 *Paso 1c (guia: README.md de CLK_CH32V203K8T_v1a): igual que el 1b (reloj del
 *sistema desde el HSI, User/system_ch32v20x.c l. 25 y 32), mas una traza de
 *SetSysClockTo96_HSI(): esa funcion guarda los registros despues de cada paso
 *de la secuencia, y main() los imprime con imprimir_traza_reloj().
 *Para recorrerla con el depurador: breakpoint en SetSysClockTo96_HSI(), en
 *User/system_ch32v20x.c, y Watch de traza_reloj / traza_n.
 */

/* debug.h trae printf por la UART y Delay_Ms/Delay_Us. A traves de
 * ch32v20x.h trae tambien todos los registros y mascaras del chip. */
#include "debug.h"

/* Global typedef */

/* Global define */

/* Global Variable */

/*********************************************************************
 * @fn      imprimir_registros_reloj
 *
 * @brief   Paso 1: imprime RCC_CTLR, RCC_CFGR0 y EXTEN_CTR, primero el
 *          valor crudo (hex) y despues cada campo por separado.
 *
 *          Como se extrae un campo:  (registro & MASCARA) >> posicion
 *          Ejemplo con HSITRIM y el valor medido en el paso 1a
 *          (ctlr = 0x03036E83):
 *
 *          1) AND con la mascara: deja solo los bits del campo y pone en
 *             0 todos los demas.
 *               RCC_HSITRIM = 0x000000F8 = ...0000 1111 1000 (bits 7..3)
 *               0x03036E83 & 0x000000F8 = 0x00000080 = 1000 0000
 *
 *          2) Corrimiento a la derecha (>>): baja el campo hasta el bit 0
 *             para leerlo como un numero normal. Se corre tantas
 *             posiciones como el numero del bit mas bajo del campo (3).
 *               0x00000080 >> 3 = 0x10 = 1 0000 = 16   -> HSITRIM = 16
 *
 *          3) (unsigned): convierte el resultado a unsigned int, que es lo
 *             que espera %u en printf. En este compilador uint32_t es
 *             "long unsigned int": mide lo mismo (32 bits), pero es otro
 *             tipo. Con los flags actuales no hay aviso; con -Wall el
 *             compilador lo marcaria como error de formato.
 *
 *          Las mascaras estan en Peripheral/inc/ch32v20x.h (l. 3886-3988)
 *          y el dibujo de cada registro en el manual de referencia.
 *
 * @return  none
 */
void imprimir_registros_reloj(void)
{
    /* RCC es un puntero a la estructura de registros del RCC, que esta en la
     * direccion 0x40021000 (ch32v20x.h, l. 919). RCC->CTLR lee el registro
     * real del hardware. Cada registro se lee una sola vez y se guarda en
     * una variable, para que todos los campos impresos sean del mismo
     * instante. */
    uint32_t ctlr = RCC->CTLR;          /* Clock Control Register         [RM pag. 41-42]   */
    uint32_t cfgr0 = RCC->CFGR0;        /* Clock Configuration Register 0 [RM pag. 43-45]   */
    uint32_t exten = EXTEN->EXTEN_CTR;  /* Extended Control Register      [RM pag. 618-619] */

    /* \r\n = retorno de carro + salto de linea: el fin de linea que esperan
     * los monitores serie */
    printf("\r\n== Paso 1: registros del reloj ==\r\n");

    /* RCC_CTLR: encendido (ON) y listo (RDY) de cada oscilador.
     * %08x = hexadecimal con 8 digitos, rellenado con ceros a la izquierda */
    printf("RCC_CTLR  = 0x%08x\r\n", (unsigned)ctlr);
    printf("  HSION=%u HSIRDY=%u HSITRIM=%u HSICAL=%u\r\n",
           (unsigned)((ctlr & RCC_HSION) >> 0),     /* 0x00000001: bit 0       -> 0 o 1 (>> 0 no mueve nada) */
           (unsigned)((ctlr & RCC_HSIRDY) >> 1),    /* 0x00000002: bit 1       -> 0 o 1   */
           (unsigned)((ctlr & RCC_HSITRIM) >> 3),   /* 0x000000F8: bits 7..3   -> 0..31   */
           (unsigned)((ctlr & RCC_HSICAL) >> 8));   /* 0x0000FF00: bits 15..8  -> 0..255  */
    printf("  HSEON=%u HSERDY=%u PLLON=%u PLLRDY=%u\r\n",
           (unsigned)((ctlr & RCC_HSEON) >> 16),    /* 0x00010000: bit 16      -> 0 o 1   */
           (unsigned)((ctlr & RCC_HSERDY) >> 17),   /* 0x00020000: bit 17      -> 0 o 1   */
           (unsigned)((ctlr & RCC_PLLON) >> 24),    /* 0x01000000: bit 24      -> 0 o 1   */
           (unsigned)((ctlr & RCC_PLLRDY) >> 25));  /* 0x02000000: bit 25      -> 0 o 1   */

    /* RCC_CFGR0: quien maneja el sistema y como se arma el PLL.
     * PLLMUL se imprime como el numero del campo: la tabla de la pag. 44
     * dice a que multiplicador corresponde (1010 = 10 -> x12). */
    printf("RCC_CFGR0 = 0x%08x\r\n", (unsigned)cfgr0);
    printf("  SWS=%u (0=HSI 1=HSE 2=PLL)  PLLSRC=%u (0=HSI 1=HSE)  PLLMUL=%u (campo)\r\n",
           (unsigned)((cfgr0 & RCC_SWS) >> 2),      /* 0x0000000C: bits 3..2   -> 0..3    */
           (unsigned)((cfgr0 & RCC_PLLSRC) >> 16),  /* 0x00010000: bit 16      -> 0 o 1   */
           (unsigned)((cfgr0 & RCC_PLLMULL) >> 18)); /* 0x003C0000: bits 21..18 -> 0..15  */

    /* EXTEN_CTR.HSIPRE: 1 = el HSI entra al PLL sin dividir por 2 */
    printf("EXTEN_CTR.HSIPRE=%u\r\n",
           (unsigned)((exten & EXTEN_PLL_HSI_PRE) >> 4)); /* 0x00000010: bit 4 -> 0 o 1 */
}

/*********************************************************************
 * @fn      imprimir_traza_reloj
 *
 * @brief   Paso 1c: imprime la traza que guardo SetSysClockTo96_HSI()
 *          (User/system_ch32v20x.c) despues de cada paso de la secuencia.
 *          Es la tabla del paso 1c armada por el propio programa: una fila
 *          por paso, con los registros crudos y los campos que cambian.
 *          Los campos se extraen igual que en imprimir_registros_reloj().
 *
 * @return  none
 */
void imprimir_traza_reloj(void)
{
    uint32_t i;

    printf("\r\n== Paso 1c: traza de SetSysClockTo96_HSI() ==\r\n");
    /* %-32s = texto alineado a la izquierda en 32 columnas */
    printf("%-32s  %-10s %-10s HSIPRE PLLSRC PLLMUL PLLON PLLRDY SW SWS\r\n",
           "paso", "RCC_CTLR", "RCC_CFGR0");
    for(i = 0; i < traza_n; i++)
    {
        uint32_t c = traza_reloj[i].ctlr;      /* RCC_CTLR de esta fila  */
        uint32_t g = traza_reloj[i].cfgr0;     /* RCC_CFGR0 de esta fila */

        printf("%-32s  0x%08x 0x%08x %6u %6u %6u %5u %6u %2u %3u\r\n",
               traza_reloj[i].paso, (unsigned)c, (unsigned)g,
               (unsigned)((traza_reloj[i].exten & EXTEN_PLL_HSI_PRE) >> 4), /* bit 4      */
               (unsigned)((g & RCC_PLLSRC) >> 16),                           /* bit 16     */
               (unsigned)((g & RCC_PLLMULL) >> 18),                          /* bits 21:18 */
               (unsigned)((c & RCC_PLLON) >> 24),                            /* bit 24     */
               (unsigned)((c & RCC_PLLRDY) >> 25),                           /* bit 25     */
               (unsigned)((g & RCC_SW) >> 0),                                /* bits 1:0   */
               (unsigned)((g & RCC_SWS) >> 2));                              /* bits 3:2   */
    }
    /* Cuantas vueltas dieron los while de espera. La CPU todavia corre con
     * el HSI a 8 MHz (sin PLL) mientras espera. */
    printf("Vueltas esperando PLLRDY=1 : %u\r\n", (unsigned)espera_pllrdy);
    printf("Vueltas esperando SWS=PLL  : %u\r\n", (unsigned)espera_sws);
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
    /* Reparte los bits de prioridad de las interrupciones: 1 bit para
     * preempcion y el resto para subprioridad. Solo guarda la opcion; la usa
     * NVIC_Init cuando se configure una interrupcion (paso 3, TIM1). */
    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);

    /* Calcula SystemCoreClock a partir de los registros del RCC y de las
     * constantes HSI_VALUE y HSE_VALUE (8 MHz). No mide nada
     * (system_ch32v20x.c, l. 130). */
    SystemCoreClockUpdate();

    /* Prepara Delay_Us/Delay_Ms con el SysTick, a partir de SystemCoreClock.
     * Si el reloj real no es el calculado, los retardos tampoco son exactos
     * (eso se mide en el paso 2). */
    Delay_Init();

    /* Configura USART1: TX en PA9, 115200 baudios, 8N1, y manda printf por
     * ahi. PA9 va al RX del WCH-LinkE, que lo entrega al PC como /dev/ttyACM0. */
    USART_Printf_Init(115200);

    /* Frecuencia calculada (no medida) del reloj del sistema */
    printf("SystemClk:%d\r\n", SystemCoreClock);
    /* Identifica el modelo y la revision del chip (CH32V203K8T: 0x203205x0,
     * ch32v20x_dbgmcu.c l. 110). No es un numero de serie: todos los K8T de
     * la misma revision dan el mismo valor. */
    printf( "ChipID:%08x\r\n", DBGMCU_GetCHIPID() );
    printf("This is printf example\r\n");

    /* Paso 1. Va despues de USART_Printf_Init, porque antes printf no tiene
     * por donde salir. */
    imprimir_registros_reloj();

    /* Paso 1c: la secuencia que dejo grabada SetSysClockTo96_HSI() */
    imprimir_traza_reloj();

    /* Sin sistema operativo, main no debe terminar: no hay a donde volver.
     * Este lazo vacio mantiene el programa vivo. */
    while(1)
    {
    }
}
