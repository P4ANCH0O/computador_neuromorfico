/********************************** (C) COPYRIGHT *******************************
 * File Name          : system_ch32v20x.h
 * Author             : WCH
 * Version            : V1.0.0
 * Date               : 2021/06/06
 * Description        : CH32V20x Device Peripheral Access Layer System Header File.
*********************************************************************************
* Copyright (c) 2021 Nanjing Qinheng Microelectronics Co., Ltd.
* Attention: This software (modified or not) and binary are used for 
* microcontroller manufactured by Nanjing Qinheng Microelectronics.
*******************************************************************************/
#ifndef __SYSTEM_ch32v20x_H 
#define __SYSTEM_ch32v20x_H

#ifdef __cplusplus
 extern "C" {
#endif 

extern uint32_t SystemCoreClock;          /* System Clock Frequency (Core Clock) */

/* System_Exported_Functions */  
extern void SystemInit(void);
extern void SystemCoreClockUpdate(void);

/* Paso 1c (agregado, no es de WCH): traza de SetSysClockTo96_HSI().
 * Cada entrada guarda los registros del reloj justo despues de un paso de
 * la secuencia. main() la imprime por la UART, y en el depurador se puede
 * ver en el panel Watch (traza_reloj, traza_n). */
#define TRAZA_MAX  8

typedef struct
{
    const char *paso;   /* que paso de la secuencia se acaba de ejecutar */
    uint32_t ctlr;      /* RCC->CTLR        */
    uint32_t cfgr0;     /* RCC->CFGR0       */
    uint32_t exten;     /* EXTEN->EXTEN_CTR */
} traza_reloj_t;

extern traza_reloj_t traza_reloj[TRAZA_MAX];
extern uint32_t traza_n;
extern uint32_t espera_pllrdy;
extern uint32_t espera_sws;

#ifdef __cplusplus
}
#endif

#endif /*__CH32V20x_SYSTEM_H */



