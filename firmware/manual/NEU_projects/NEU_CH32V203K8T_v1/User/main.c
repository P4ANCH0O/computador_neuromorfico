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
 *A pedido del usuario, este codigo lo escribio Claude (2026-10-06), con un
 *comentario en cada linea para estudiarlo.
 *
 *Que hace:
 *  - PA5 es la salida, el "axon": cada PERIODO_MS, main() saca un pulso corto.
 *  - PA6 es la entrada, la "dendrita": cada flanco de subida dispara la
 *    interrupcion EXTI6, y EXTI9_5_IRQHandler() suma 1 a "recibidos".
 *  - PA0 maneja el LED1 (jumper del blink): cambia con cada spike recibido.
 *  - Por la UART imprime "emitidos" y "recibidos". Con el jumper PA5 -> PA6
 *    deberian ser iguales.
 *
 *Montaje: un jumper de PA5 a PA6 en el header P1 (estan lado a lado).
 *Reloj del sistema: HSI (User/system_ch32v20x.c, l. 25 comentada y l. 32
 *activa), como en todas las versiones NEU: la red no usa el cristal.
 */

/* debug.h trae printf (por USART1, PA9) y Delay_Ms/Delay_Us. A traves de
 * ch32v20x.h trae tambien todos los registros y mascaras del chip, y las
 * funciones de la biblioteca de WCH (Peripheral/src/). */
#include "debug.h"

/* Global typedef */

/* Global define */

/* ---- Las perillas de la etapa 1 (GUIA.md, partes 1b y 1c) ----
 * Se cambia UNA, se compila (F7) y se flashea (F8), y se compara
 * "recibidos" con "emitidos". */

/* 1b. Ancho del pulso, en microsegundos. Probar 100, 10, 1 y 0.
 * Con 0 no se llama a Delay_Us: el pulso dura solo lo que tardan dos
 * escrituras seguidas al GPIO (el pulso mas corto posible). */
#define ANCHO_US     10

/* 1c. Como queda la entrada PA6 cuando nadie la maneja:
 *   GPIO_Mode_IPD         = entrada con pull-down: un cable suelto lee 0
 *   GPIO_Mode_IN_FLOATING = entrada flotante: un cable suelto lee ruido */
#define ENTRADA_PA6  GPIO_Mode_IPD

/* 1c. Que flanco de PA6 dispara la interrupcion:
 *   EXTI_Trigger_Rising         = solo el de subida (0 -> 1)
 *   EXTI_Trigger_Rising_Falling = subida y bajada: 2 por cada spike */
#define FLANCO       EXTI_Trigger_Rising

/* Cada cuanto se emite un spike, en milisegundos */
#define PERIODO_MS   1000

/* Global Variable */

/* Cuantos spikes llegaron por PA6. La escribe la interrupcion y la lee
 * main(): por eso es 'volatile' (CLK v3). Sin volatile, el compilador
 * podria guardar una copia en un registro de la CPU y no ver los cambios. */
volatile uint32_t recibidos = 0;

/* Declaracion de la rutina de interrupcion con el atributo propio de WCH:
 * le dice al compilador que guarde y restaure los registros y que vuelva
 * con la instruccion de retorno de interrupcion (igual que en CLK v3). */
void EXTI9_5_IRQHandler(void) __attribute__((interrupt("WCH-Interrupt-fast")));

/*********************************************************************
 * @fn      EXTI9_5_IRQHandler
 *
 * @brief   Se ejecuta sola cada vez que llega un flanco a PA6.
 *          El nombre tiene que ser EXACTO: es el que esta en la tabla de
 *          vectores (Startup/startup_ch32v20x_D6.S, l. 64). Si se escribe
 *          mal, la CPU cae en el lazo infinito de los manejadores por
 *          defecto (l. 176 y 199-200) y el chip queda colgado.
 *          Las lineas EXTI 5, 6, 7, 8 y 9 comparten esta misma interrupcion
 *          [RM pag. 89], asi que primero se pregunta si fue la linea 6.
 *
 * @return  none
 */
void EXTI9_5_IRQHandler(void)
{
    /* EXTI_GetITStatus() mira el bit 6 de EXTI_INTFR, el flag de la linea 6
     * [RM pag. 103]. RESET = 0, o sea "no fue la linea 6" */
    if(EXTI_GetITStatus(EXTI_Line6) != RESET)
    {
        /* Un spike mas */
        recibidos++;

        /* Borra el flag. En EXTI_INTFR el flag se borra escribiendo un 1
         * [RM pag. 103]. Si no se borra, la interrupcion se repite sin parar */
        EXTI_ClearITPendingBit(EXTI_Line6);
    }
}

/*********************************************************************
 * @fn      spike_init
 *
 * @brief   Configura el axon (PA5), la dendrita (PA6 con EXTI6) y el LED
 *          (PA0). Son los pasos de la GUIA.md, etapa 1a.
 *
 * @return  none
 */
void spike_init(void)
{
    /* Estructuras de la biblioteca de WCH: se llenan los campos y despues
     * se pasan a la funcion *_Init(), que escribe los registros.
     * "= {0}" las deja en cero para no arrastrar basura. */
    GPIO_InitTypeDef gpio = {0};
    EXTI_InitTypeDef exti = {0};
    NVIC_InitTypeDef nvic = {0};

    /* 1) Darle reloj a GPIOA y a AFIO, que estan en el bus APB2
     *    (RCC_APB2PCENR, bits IOPAEN y AFIOEN [RM pag. 53]). Sin reloj, el
     *    periferico esta apagado (CLK v2). AFIO hace falta porque ahi esta
     *    AFIO_EXTICR2, el registro que conecta la linea EXTI6 al puerto A. */
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA | RCC_APB2Periph_AFIO, ENABLE);

    /* 2) PA5 (axon) y PA0 (LED): salidas push-pull. Push-pull = el pin
     *    empuja a 3,3 V para el 1 y tira a 0 V para el 0. En GPIOA_CFGLR
     *    queda MODE = 11 (salida, 50 MHz) y CNF = 00 (push-pull) [RM pag. 145] */
    gpio.GPIO_Pin = GPIO_Pin_5 | GPIO_Pin_0;    /* los dos pines a la vez (OR de bits) */
    gpio.GPIO_Mode = GPIO_Mode_Out_PP;          /* salida push-pull */
    gpio.GPIO_Speed = GPIO_Speed_50MHz;         /* velocidad maxima de los flancos */
    GPIO_Init(GPIOA, &gpio);                    /* escribe GPIOA_CFGLR */
    GPIO_ResetBits(GPIOA, GPIO_Pin_5 | GPIO_Pin_0);   /* empiezan en 0 (GPIOA_BCR) */

    /* 3) PA6 (dendrita): entrada. Con GPIO_Mode_IPD queda MODE = 00
     *    (entrada) y CNF = 10 (con pull), y la biblioteca pone en 0 el bit 6
     *    de GPIOA_OUTDR, que en este modo elige pull-down [RM pag. 145-147] */
    gpio.GPIO_Pin = GPIO_Pin_6;
    gpio.GPIO_Mode = ENTRADA_PA6;               /* la perilla de 1c */
    GPIO_Init(GPIOA, &gpio);

    /* 4) La linea EXTI 6 puede venir del pin 6 de cualquier puerto (PA6,
     *    PB6, PC6...). Aqui se elige el puerto A: AFIO_EXTICR2, campo EXTI6
     *    (bits 11:8) = 0000 [RM pag. 156] */
    GPIO_EXTILineConfig(GPIO_PortSourceGPIOA, GPIO_PinSource6);

    /* 5) Configurar la linea 6 de EXTI [RM pag. 101-102] */
    exti.EXTI_Line = EXTI_Line6;                /* la linea 6 (bit 6 de cada registro EXTI) */
    exti.EXTI_Mode = EXTI_Mode_Interrupt;       /* interrupcion (EXTI_INTENR), no evento */
    exti.EXTI_Trigger = FLANCO;                 /* la perilla de 1c: EXTI_RTENR y/o EXTI_FTENR */
    exti.EXTI_LineCmd = ENABLE;                 /* habilitar la linea */
    EXTI_Init(&exti);

    /* 6) Borrar el flag ANTES de habilitar la interrupcion, por si quedo en
     *    1 durante la configuracion (la misma trampa del UIF en CLK v3) */
    EXTI_ClearITPendingBit(EXTI_Line6);

    /* 7) Habilitar la interrupcion en el PFIC, el controlador de
     *    interrupciones del nucleo. EXTI9_5_IRQn es la n.o 39 de la tabla
     *    de vectores [RM pag. 88-89]. La biblioteca la llama NVIC por
     *    herencia de los ARM, pero configura el PFIC.
     *    Igual que en CLK v3: la interrupcion se habilita en DOS lugares,
     *    en el periferico (paso 5) y en el PFIC (aqui). */
    nvic.NVIC_IRQChannel = EXTI9_5_IRQn;
    nvic.NVIC_IRQChannelPreemptionPriority = 1;
    nvic.NVIC_IRQChannelSubPriority = 1;
    nvic.NVIC_IRQChannelCmd = ENABLE;
    NVIC_Init(&nvic);
}

/*********************************************************************
 * @fn      imprimir_config
 *
 * @brief   Imprime como quedaron los registros despues de spike_init(),
 *          campo por campo, con la tecnica del CLK v1a:
 *          (registro & MASCARA) >> posicion.
 *          Cada pin ocupa 4 bits de GPIOA_CFGLR [RM pag. 145]:
 *            MODE (2 bits): 0 = entrada, 3 = salida a 50 MHz
 *            CNF  (2 bits) con MODE = 0: 1 = flotante, 2 = con pull
 *            CNF  (2 bits) con MODE > 0: 0 = push-pull
 *
 * @return  none
 */
void imprimir_config(void)
{
    /* Cada registro se lee una sola vez (una "foto", como en CLK v1a) */
    uint32_t cfglr = GPIOA->CFGLR;          /* configuracion de PA0..PA7       */
    uint32_t outdr = GPIOA->OUTDR;          /* salida, o pull-up/down si entrada */
    uint32_t exticr2 = AFIO->EXTICR[1];     /* EXTICR[0] es EXTICR1; [1] es EXTICR2 */

    printf("GPIOA_CFGLR = 0x%08x\r\n", (unsigned)cfglr);

    /* PA5: MODE en los bits 21..20 y CNF en los 23..22 */
    printf("  PA5: MODE=%u CNF=%u   (3 0 = salida push-pull)\r\n",
           (unsigned)((cfglr & GPIO_CFGLR_MODE5) >> 20),   /* mascara 0x00300000 */
           (unsigned)((cfglr & GPIO_CFGLR_CNF5) >> 22));   /* mascara 0x00C00000 */

    /* PA6: MODE en los bits 25..24 y CNF en los 27..26 */
    printf("  PA6: MODE=%u CNF=%u   (0 2 = entrada con pull, 0 1 = flotante)\r\n",
           (unsigned)((cfglr & GPIO_CFGLR_MODE6) >> 24),   /* mascara 0x03000000 */
           (unsigned)((cfglr & GPIO_CFGLR_CNF6) >> 26));   /* mascara 0x0C000000 */

    /* Con PA6 en modo "con pull", el bit 6 de OUTDR elige: 0 = pull-down */
    printf("GPIOA_OUTDR.ODR6 = %u   (con pull: 0 = pull-down, 1 = pull-up)\r\n",
           (unsigned)((outdr & GPIO_OUTDR_ODR6) >> 6));     /* mascara 0x0040 */

    /* Que puerto alimenta la linea EXTI 6 (bits 11..8 de AFIO_EXTICR2) */
    printf("AFIO_EXTICR2.EXTI6 = %u   (0 = puerto A)\r\n",
           (unsigned)((exticr2 & AFIO_EXTICR2_EXTI6) >> 8)); /* mascara 0x0F00 */

    /* Los tres bits de la linea 6 en EXTI: interrupcion habilitada,
     * flanco de subida y flanco de bajada (todos en el bit 6) */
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
    uint32_t emitidos = 0;      /* spikes que salieron por PA5 */
    uint32_t r;                 /* copia de "recibidos" para imprimir */

    /* Igual que en la plantilla (explicado en CLK_CH32V203K8T_v1a/User/main.c) */
    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);   /* reparte las prioridades */
    SystemCoreClockUpdate();                          /* calcula (no mide) SystemCoreClock */
    Delay_Init();                                     /* prepara Delay_Us/Delay_Ms */
    USART_Printf_Init(115200);                        /* printf por PA9 a 115200 baudios */
    printf("SystemClk:%d\r\n", SystemCoreClock);
    printf( "ChipID:%08x\r\n", DBGMCU_GetCHIPID() );
    printf("This is printf example\r\n");

    /* Configura los pines y la interrupcion, y muestra como quedaron */
    spike_init();
    printf("\r\n== NEU etapa 1: spike por PA5, recibido por PA6 (EXTI6) ==\r\n");
    printf("Pulso de %u us (0 = sin Delay_Us), uno cada %u ms\r\n",
           (unsigned)ANCHO_US, (unsigned)PERIODO_MS);
    imprimir_config();
    printf("emitidos  recibidos\r\n");

    /* Sin sistema operativo, main() no termina nunca */
    while(1)
    {
        /* El spike: PA5 sube a 1 (GPIOA_BSHR), espera ANCHO_US y baja a 0
         * (GPIOA_BCR) [RM pag. 147]. Con el jumper, el flanco de subida
         * llega a PA6 y la interrupcion se ejecuta sola. */
        GPIO_SetBits(GPIOA, GPIO_Pin_5);
#if ANCHO_US > 0
        Delay_Us(ANCHO_US);     /* "#if" lo decide el preprocesador (CLK v1b): con 0, esta linea no existe */
#endif
        GPIO_ResetBits(GPIOA, GPIO_Pin_5);
        emitidos++;

        /* Se espera ANTES de leer el contador: asi la interrupcion ya conto
         * este spike, incluso con el pulso mas corto */
        Delay_Ms(PERIODO_MS);
        r = recibidos;          /* una sola lectura: los dos printf ven el mismo valor */

        /* LED1 (PA0): encendido si r es impar y apagado si es par, asi que
         * cambia de estado con cada spike recibido. (r & 1) es el bit 0 de r */
        GPIO_WriteBit(GPIOA, GPIO_Pin_0, (r & 1) ? Bit_SET : Bit_RESET);

        /* %8u y %9u: numero sin signo alineado en 8 y 9 columnas */
        printf("%8u  %9u\r\n", (unsigned)emitidos, (unsigned)r);
    }
}
