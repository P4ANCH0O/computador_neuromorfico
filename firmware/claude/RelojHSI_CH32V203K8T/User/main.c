/********************************** (C) COPYRIGHT *******************************
 * File Name          : main.c
 * Author             : Claude Code (basado en el EVT de WCH RCC/HSI_Calibration)
 * Version            : V1.0.0
 * Date               : 2026/10/02
 * Description        : Experimentos E1-E3 sobre el oscilador interno HSI.
 *                      Ver docs/conceptos/relojes-hsi-hse.md (paso 10).
 *********************************************************************************/

/*
 *@Note
 * El sistema corre a 96 MHz desde el HSI (HSI x 12, ver system_ch32v20x.c).
 * Para medir el HSI se usa el cristal como regla, igual que el EVT HSI_Calibration:
 *  - el RTC cuenta tics de HSE/128 (o HSE/512, segun la revision del chip);
 *  - TIM1, que va con el HSI, interrumpe cada GATE_MS milisegundos "segun el HSI";
 *  - si el HSI va rapido, la ventana dura menos y el RTC cuenta menos tics.
 *    f_HSI = 8 MHz * (tics esperados / tics contados).
 * No hace falta ningun cable. MCO = HSI sale por PA8 para verlo con un osciloscopio.
 *
 *  E1: imprime el estado del reloj (HSICAL, HSITRIM, SWS, PLL...).
 *  E2: barre HSITRIM de 0 a 31, mide f_HSI en cada paso y elige el mas cercano a 8 MHz.
 *  E2b: mide el HSI contra el LSI con el HSE apagado y encendido, para ver si el
 *       cristal "tira" del HSI cuando sus frecuencias estan cerca (enganche).
 *  E3: imprime por la UART con cada HSITRIM; la ultima linea legible marca el limite
 *      de tolerancia de la UART (el WCH-LinkE recibe con su propio reloj).
 *  E3b: como HSITRIM solo cubre ~-4 %/+3 %, desajusta ademas el BRR para buscar el limite.
 *  E2c: prueba de fase de 64 s contra el HSE en trim mejor-1, mejor y mejor+1.
 *  Despues queda midiendo f_HSI (promedio de 8 s) para ver la deriva termica.
 *
 * USART1_Tx(PA9) a 115200. LED1 (PA0) avanza con el barrido, LED2 (PA1) late en el monitor.
 */

#include "debug.h"

/* Ventana de medicion de TIM1 */
#define GATE_MS        500
#define MONITOR_N      16
#define TRIM_DEFAULT   16
#define TRIM_MAX       31

#define LED1_PIN       GPIO_Pin_0
#define LED2_PIN       GPIO_Pin_1

/* Lo escribe la interrupcion de TIM1 al final de cada ventana */
volatile uint32_t rtc_ultimo = 0;
volatile uint32_t rtc_cuentas = 0;
volatile uint32_t ventanas = 0;

/* Division HSE -> RTC: 128 o 512 segun la revision del chip [RM pag. 56] */
uint32_t rtc_div = 512;
uint8_t trim_actual = TRIM_DEFAULT;

uint32_t cuentas_tabla[TRIM_MAX + 1];
uint32_t hz_tabla[TRIM_MAX + 1];

void TIM1_UP_IRQHandler(void) __attribute__((interrupt("WCH-Interrupt-fast")));
void TIM1_UP_IRQHandler(void)
{
    uint32_t ahora = RTC_GetCounter();

    rtc_cuentas = ahora - rtc_ultimo;
    rtc_ultimo = ahora;
    ventanas++;
    TIM_ClearITPendingBit(TIM1, TIM_IT_Update);
}

/*********************************************************************
 * @fn      esperar_ventana
 *
 * @brief   Espera a que termine la ventana en curso.
 *
 * @return  tics del RTC contados en esa ventana
 */
uint32_t esperar_ventana(void)
{
    uint32_t n = ventanas;

    while(ventanas == n)
    {
    }
    return rtc_cuentas;
}

/*********************************************************************
 * @fn      medir_cuentas
 *
 * @brief   Descarta la ventana en curso (puede venir de antes de un cambio
 *          de HSITRIM) y devuelve la siguiente, completa.
 *
 * @return  tics del RTC en una ventana de GATE_MS
 */
uint32_t medir_cuentas(void)
{
    esperar_ventana();
    return esperar_ventana();
}

/*********************************************************************
 * @fn      hsi_hz
 *
 * @brief   Frecuencia del HSI a partir de los tics del RTC en "ms" milisegundos
 *          medidos con el HSI.
 *
 * @return  f_HSI en Hz
 */
uint32_t hsi_hz(uint32_t cuentas, uint32_t ms)
{
    uint64_t num = (uint64_t)HSI_VALUE * (HSE_VALUE / 1000) * ms;
    uint64_t den = (uint64_t)rtc_div * cuentas;

    return (uint32_t)((num + den / 2) / den);
}

int32_t ppm_de(uint32_t hz, uint32_t nominal)
{
    return (int32_t)(((int64_t)hz - nominal) * 1000000 / (int64_t)nominal);
}

/* Imprime ppm como porcentaje con 2 decimales: +1.23 % */
void imprimir_pct(int32_t ppm)
{
    int32_t c = (ppm >= 0 ? ppm + 50 : ppm - 50) / 100;
    uint32_t a = (c < 0) ? (uint32_t)(-c) : (uint32_t)c;

    printf("%c%u.%02u %%", (c < 0) ? '-' : '+', (unsigned)(a / 100), (unsigned)(a % 100));
}

/* Espera a que salga el ultimo bit por la UART antes de tocar el reloj */
void uart_vaciar(void)
{
    while(USART_GetFlagStatus(USART1, USART_FLAG_TC) == RESET)
    {
    }
}

/*********************************************************************
 * @fn      trim_ir_a
 *
 * @brief   Lleva HSITRIM al valor pedido de a un paso, para que el PLL
 *          (HSI x 12) siga el cambio sin saltos grandes.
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

void led_alternar(uint16_t pin)
{
    GPIO_WriteBit(GPIOA, pin, (BitAction)!GPIO_ReadOutputDataBit(GPIOA, pin));
}

/*********************************************************************
 * @fn      gpio_init
 *
 * @brief   LED1/LED2 en PA0/PA1 y MCO = HSI en PA8 (como el EVT RCC/MCO).
 */
void gpio_init(void)
{
    GPIO_InitTypeDef GPIO_InitStructure = {0};

    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);

    GPIO_InitStructure.GPIO_Pin = LED1_PIN | LED2_PIN;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOA, &GPIO_InitStructure);

    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_8;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
    GPIO_Init(GPIOA, &GPIO_InitStructure);
    RCC_MCOConfig(RCC_MCO_HSI);
}

/*********************************************************************
 * @fn      e1_estado
 *
 * @brief   E1: imprime los bits del reloj [RM pag. 41-46, 618-619].
 */
void e1_estado(void)
{
    uint32_t ctlr = RCC->CTLR;
    uint32_t cfgr0 = RCC->CFGR0;
    uint32_t pllmul = ((cfgr0 >> 18) & 0x0F) + 2;

    if(pllmul == 17)
    {
        pllmul = 18;
    }

    printf("\r\n== E1: estado del reloj ==\r\n");
    printf("RCC_CTLR  = 0x%08x\r\n", (unsigned)ctlr);
    printf("  HSION=%u HSIRDY=%u HSITRIM=%u HSICAL=%u (0x%02x, calibracion de fabrica)\r\n",
           (unsigned)(ctlr & 1), (unsigned)((ctlr >> 1) & 1), (unsigned)((ctlr >> 3) & 0x1F),
           (unsigned)((ctlr >> 8) & 0xFF), (unsigned)((ctlr >> 8) & 0xFF));
    printf("  HSEON=%u HSERDY=%u PLLON=%u PLLRDY=%u CSSON=%u\r\n",
           (unsigned)((ctlr >> 16) & 1), (unsigned)((ctlr >> 17) & 1), (unsigned)((ctlr >> 24) & 1),
           (unsigned)((ctlr >> 25) & 1), (unsigned)((ctlr >> 19) & 1));
    printf("RCC_CFGR0 = 0x%08x\r\n", (unsigned)cfgr0);
    printf("  SWS=%u (0=HSI 1=HSE 2=PLL)  PLLSRC=%u (0=HSI 1=HSE)  PLLMUL=x%u  MCO=%u\r\n",
           (unsigned)((cfgr0 >> 2) & 3), (unsigned)((cfgr0 >> 16) & 1), (unsigned)pllmul,
           (unsigned)((cfgr0 >> 24) & 0x0F));
    printf("EXTEN_CTR.HSIPRE=%u (1 = entra el HSI sin dividir al PLL)\r\n",
           (unsigned)((EXTEN->EXTEN_CTR & EXTEN_PLL_HSI_PRE) ? 1 : 0));
}

/*********************************************************************
 * @fn      esperar_flag
 *
 * @brief   Espera un flag de RCC (HSERDY, LSIRDY) hasta 500 ms.
 *
 * @return  ms que tardo, o -1 si no llego
 */
int esperar_flag(uint8_t flag)
{
    int t;

    for(t = 0; RCC_GetFlagStatus(flag) == RESET; t++)
    {
        if(t >= 500)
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
 * @brief   RTC contando HSE/128 (o /512), como en el EVT HSI_Calibration,
 *          o contando el LSI (para E2b).
 *
 * @param   fuente - RCC_RTCCLKSource_HSE_Div128 o RCC_RTCCLKSource_LSI
 *
 * @return  ms que tardo el oscilador en arrancar, o -1 si no arranco
 */
int rtc_init(uint32_t fuente)
{
    int t;

    RCC_APB1PeriphClockCmd(RCC_APB1Periph_PWR | RCC_APB1Periph_BKP, ENABLE);
    PWR_BackupAccessCmd(ENABLE);
    /* Reset del dominio de respaldo: RTCSEL solo se puede elegir despues de uno */
    BKP_DeInit();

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

    /* RTCSEL = 11 (HSE dividido, la division depende del chip: ver rtc_div) o 10 (LSI) */
    RCC_RTCCLKConfig(fuente);
    RCC_RTCCLKCmd(ENABLE);
    RTC_WaitForLastTask();
    RTC_WaitForSynchro();
    /* Prescaler 0: el contador avanza con cada tic de RTCCLK */
    RTC_SetPrescaler(0);
    RTC_WaitForLastTask();

    /* Mismo criterio que el EVT para saber si el chip divide por 128 o por 512 */
    if((*(uint32_t *)0x40022030) & 0x0F000000)
    {
        rtc_div = 128;
    }
    return t;
}

/*********************************************************************
 * @fn      tim1_ventana_init
 *
 * @brief   TIM1 interrumpe cada GATE_MS (contados con el HSI).
 *          ARR = N - 1 para que la ventana tenga exactamente N tics.
 */
void tim1_ventana_init(void)
{
    TIM_TimeBaseInitTypeDef TIM_TimeBaseInitStructure = {0};
    NVIC_InitTypeDef NVIC_InitStructure = {0};
    RCC_ClocksTypeDef RCC_Clocks;

    RCC_GetClocksFreq(&RCC_Clocks);
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_TIM1, ENABLE);

    /* Tic de 100 us, ventana de GATE_MS */
    TIM_TimeBaseInitStructure.TIM_Prescaler = RCC_Clocks.PCLK2_Frequency / 10000 - 1;
    TIM_TimeBaseInitStructure.TIM_Period = GATE_MS * 10 - 1;
    TIM_TimeBaseInitStructure.TIM_ClockDivision = TIM_CKD_DIV1;
    TIM_TimeBaseInitStructure.TIM_CounterMode = TIM_CounterMode_Up;
    TIM_TimeBaseInit(TIM1, &TIM_TimeBaseInitStructure);
    TIM_ClearITPendingBit(TIM1, TIM_IT_Update);

    NVIC_InitStructure.NVIC_IRQChannel = TIM1_UP_IRQn;
    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 1;
    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 1;
    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
    NVIC_Init(&NVIC_InitStructure);

    TIM_ITConfig(TIM1, TIM_IT_Update, ENABLE);
    rtc_ultimo = RTC_GetCounter();
    TIM_Cmd(TIM1, ENABLE);
}

/*********************************************************************
 * @fn      e2_barrido
 *
 * @brief   E2: mide f_HSI para HSITRIM = 0..31.
 *
 * @return  HSITRIM con la frecuencia mas cercana a 8 MHz
 */
uint8_t e2_barrido(void)
{
    uint8_t t, mejor = TRIM_DEFAULT;
    int32_t ppm, ppm_mejor = 0x7FFFFFFF;

    printf("\r\n== E2: barrido de HSITRIM 0..31 ==\r\n");
    printf("La UART queda muda ~35 s mientras se desajusta el reloj (LED1 avanza).\r\n");
    uart_vaciar();

    trim_ir_a(0);
    for(t = 0; t <= TRIM_MAX; t++)
    {
        trim_ir_a(t);
        cuentas_tabla[t] = medir_cuentas();
        led_alternar(LED1_PIN);
    }
    trim_ir_a(TRIM_DEFAULT);
    Delay_Ms(10);

    for(t = 0; t <= TRIM_MAX; t++)
    {
        hz_tabla[t] = hsi_hz(cuentas_tabla[t], GATE_MS);
        ppm = ppm_de(hz_tabla[t], HSI_VALUE);
        if((ppm < 0 ? -ppm : ppm) < (ppm_mejor < 0 ? -ppm_mejor : ppm_mejor))
        {
            ppm_mejor = ppm;
            mejor = t;
        }
    }

    printf("RTC = HSE/%u, ventana = %u ms -> %u tics esperados a 8 MHz exactos\r\n",
           (unsigned)rtc_div, GATE_MS, (unsigned)(HSE_VALUE / 1000 * GATE_MS / rtc_div));
    printf("trim  tics    f_HSI [Hz]  error      paso [Hz]\r\n");
    for(t = 0; t <= TRIM_MAX; t++)
    {
        printf(" %2u   %6u  %8u   ", t, (unsigned)cuentas_tabla[t], (unsigned)hz_tabla[t]);
        imprimir_pct(ppm_de(hz_tabla[t], HSI_VALUE));
        if(t > 0)
        {
            printf("  %+6d", (int)hz_tabla[t] - (int)hz_tabla[t - 1]);
        }
        else
        {
            printf("       -");
        }
        if(t == TRIM_DEFAULT)
        {
            printf("  <- fabrica");
        }
        if(t == mejor)
        {
            printf("  <- mas cerca de 8 MHz");
        }
        printf("\r\n");
    }
    printf("Paso promedio: %d Hz\r\n", (int)(hz_tabla[TRIM_MAX] - hz_tabla[0]) / TRIM_MAX);
    return mejor;
}

/*********************************************************************
 * @fn      medir_n
 *
 * @brief   Descarta la ventana en curso y suma las n siguientes.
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
 * @fn      e2b_enganche
 *
 * @brief   E2b: ¿el HSI se "engancha" al cristal cuando estan cerca?
 *          Se usa el LSI como regla (no depende del HSE) y se mide el HSI con
 *          el HSE apagado, encendido y apagado otra vez. El LSI cuenta la
 *          duracion de cada ventana: si el HSI se acelera, cuenta menos.
 *          corrimiento = cuanto mas rapido va el HSI con el HSE encendido.
 *          Deja el RTC contando el HSE otra vez al terminar.
 */
#define E2B_N          8

void e2b_enganche(uint8_t desde, uint8_t hasta, uint8_t mejor)
{
    uint8_t t;
    uint32_t a, b, c;
    int32_t ppm;

    printf("\r\n== E2b: se engancha el HSI al HSE? (regla: LSI, %u s por medida) ==\r\n",
           E2B_N * GATE_MS / 1000);
    printf("trim  tics LSI: HSE off   HSE on    HSE off   HSI con HSE on\r\n");
    uart_vaciar();
    rtc_init(RCC_RTCCLKSource_LSI);

    for(t = desde; t <= hasta; t++)
    {
        trim_ir_a(t);
        RCC_HSEConfig(RCC_HSE_OFF);
        a = medir_n(E2B_N);
        RCC_HSEConfig(RCC_HSE_ON);
        esperar_flag(RCC_FLAG_HSERDY);
        b = medir_n(E2B_N);
        RCC_HSEConfig(RCC_HSE_OFF);
        c = medir_n(E2B_N);

        ppm = (int32_t)(((int64_t)a + c - 2 * (int64_t)b) * 1000000 / (2 * (int64_t)b));
        printf(" %2u            %7u  %7u  %7u   %+6d ppm\r\n",
               t, (unsigned)a, (unsigned)b, (unsigned)c, (int)ppm);
    }

    trim_ir_a(mejor);
    rtc_init(RCC_RTCCLKSource_HSE_Div128);
}

/*********************************************************************
 * @fn      e2c_fase
 *
 * @brief   E2c: prueba de fase contra el HSE durante E2C_VENTANAS ventanas.
 *          Si el HSI esta enganchado al cristal, la cuenta acumulada del RTC
 *          coincide con la esperada (desvio 0 tics) y las ventanas alternan
 *          7812/7813 sin repetirse (fase fija). Si va libre, el desvio crece
 *          con el tiempo. Resolucion: 1 tic en E2C_VENTANAS ventanas.
 */
#define E2C_VENTANAS   128

void e2c_fase(uint8_t desde, uint8_t hasta, uint8_t mejor)
{
    uint8_t t;
    int n, repetidas;
    uint32_t c, anterior, total;
    int64_t esperado_x2, desvio_x2;
    int32_t ppm_x100;
    uint32_t a, d;

    printf("\r\n== E2c: enganche de fase con el HSE (%u s por trim) ==\r\n",
           E2C_VENTANAS * GATE_MS / 1000);
    printf("trim  tics totales  desvio [tics]  f_HSI-8MHz [ppm]  ventanas repetidas\r\n");
    for(t = desde; t <= hasta; t++)
    {
        uart_vaciar();
        trim_ir_a(t);
        esperar_ventana();
        anterior = esperar_ventana();
        total = anterior;
        repetidas = 0;
        for(n = 1; n < E2C_VENTANAS; n++)
        {
            c = esperar_ventana();
            if(c == anterior)
            {
                repetidas++;
            }
            anterior = c;
            total += c;
        }
        /* Tics esperados si f_HSI = 8 MHz exactos (x2 para no perder el 0,5) */
        esperado_x2 = (int64_t)E2C_VENTANAS * 2 * (HSE_VALUE / 1000) * GATE_MS / rtc_div;
        desvio_x2 = 2 * (int64_t)total - esperado_x2;
        /* f_HSI/8MHz - 1 = esperado/total - 1, en centesimas de ppm */
        ppm_x100 = (int32_t)((esperado_x2 - 2 * (int64_t)total) * 100000000 / (2 * (int64_t)total));
        a = (ppm_x100 < 0) ? (uint32_t)(-ppm_x100) : (uint32_t)ppm_x100;
        d = (desvio_x2 < 0) ? (uint32_t)(-desvio_x2) : (uint32_t)desvio_x2;
        printf(" %2u   %10u   %c%5u.%u        %c%u.%02u            %d\r\n", t, (unsigned)total,
               (desvio_x2 < 0) ? '-' : '+', (unsigned)(d / 2), (unsigned)(d % 2) * 5,
               (ppm_x100 < 0) ? '-' : '+', (unsigned)(a / 100), (unsigned)(a % 100), repetidas);
    }
    uart_vaciar();
    trim_ir_a(mejor);
}

/*********************************************************************
 * @fn      e3_uart
 *
 * @brief   E3: imprime con cada HSITRIM, subiendo hasta 31 y bajando hasta 0.
 *          El error de cada linea = error del HSI (tabla de E2) + cuantizacion del BRR.
 */
void e3_uart(uint8_t mejor)
{
    RCC_ClocksTypeDef RCC_Clocks;
    int32_t ppm_brr;
    int t, k, paso;

    RCC_GetClocksFreq(&RCC_Clocks);
    ppm_brr = ppm_de(RCC_Clocks.PCLK2_Frequency / USART1->BRR, 115200);

    printf("\r\n== E3: tolerancia de la UART ==\r\n");
    printf("BRR=%u -> error de cuantizacion del baud: ", (unsigned)USART1->BRR);
    imprimir_pct(ppm_brr);
    printf("\r\nLa ultima linea legible en cada direccion marca el limite.\r\n");

    for(paso = 1; paso >= -1; paso -= 2)
    {
        for(t = mejor; t >= 0 && t <= TRIM_MAX; t += paso)
        {
            uart_vaciar();
            trim_ir_a((uint8_t)t);
            Delay_Ms(20);
            for(k = 0; k < 2; k++)
            {
                printf("E3 trim=%2d err=", t);
                imprimir_pct(ppm_de(hz_tabla[t], HSI_VALUE) + ppm_brr);
                printf(" ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789\r\n");
            }
        }
        uart_vaciar();
        trim_ir_a(mejor);
        Delay_Ms(20);
        printf("E3 vuelta a trim=%u\r\n", mejor);
    }
}

/*********************************************************************
 * @fn      e3b_brr
 *
 * @brief   E3b: HSITRIM solo llega a unos -4 % / +3 %. Para encontrar el limite
 *          real, con el HSI ya calibrado se desajusta ademas el divisor de la UART
 *          (BRR) de a 2 LSB (~0,24 %) hasta +-E3B_MAX_PPM.
 *          error = (f_PCLK2 real / BRR) / 115200 - 1, con f_PCLK2 = f_HSI medido x 12.
 */
#define E3B_MAX_PPM    90000

void e3b_brr(uint8_t mejor)
{
    uint32_t brr0 = USART1->BRR;
    uint64_t pclk2 = (uint64_t)hz_tabla[mejor] * 12;
    int32_t ppm;
    int dir;
    uint32_t brr;

    printf("\r\n== E3b: desajuste extra con el BRR (HSITRIM=%u) ==\r\n", mejor);
    for(dir = -1; dir <= 1; dir += 2)
    {
        for(brr = brr0;; brr += dir * 2)
        {
            ppm = (int32_t)(((int64_t)(pclk2 / brr) - 115200) * 1000000 / 115200);
            if((ppm < 0 ? -ppm : ppm) > E3B_MAX_PPM)
            {
                break;
            }
            uart_vaciar();
            USART1->BRR = brr;
            printf("E3b brr=%u err=", (unsigned)brr);
            imprimir_pct(ppm);
            printf(" ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789\r\n");
        }
        uart_vaciar();
        USART1->BRR = brr0;
        printf("E3b vuelta a BRR=%u\r\n", (unsigned)brr0);
    }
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
    uint8_t mejor;
    uint32_t hz, c, suma = 0, llenas = 0, i = 0;
    uint32_t anillo[MONITOR_N] = {0};

    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_1);
    SystemCoreClockUpdate();
    Delay_Init();
    USART_Printf_Init(115200);
    gpio_init();

    printf("\r\n\r\nRelojHSI_CH32V203K8T\r\n");
    printf("SystemClk:%u (HSI x 12)\r\n", (unsigned)SystemCoreClock);
    printf("ChipID:%08x\r\n", (unsigned)DBGMCU_GetCHIPID());
    trim_actual = (uint8_t)((RCC->CTLR >> 3) & 0x1F);

    e1_estado();

    arranque = rtc_init(RCC_RTCCLKSource_HSE_Div128);
    if(arranque < 0)
    {
        printf("ERROR: el HSE no arranco, no hay referencia para medir.\r\n");
        while(1)
        {
            led_alternar(LED1_PIN);
            Delay_Ms(100);
        }
    }
    printf("HSE (cristal) listo en ~%d ms, RTC = HSE/%u\r\n", arranque, (unsigned)rtc_div);

    tim1_ventana_init();
    hz = hsi_hz(medir_cuentas(), GATE_MS);
    printf("f_HSI con HSITRIM=%u: %u Hz (", trim_actual, (unsigned)hz);
    imprimir_pct(ppm_de(hz, HSI_VALUE));
    printf(")\r\n");

    mejor = e2_barrido();
    e2b_enganche((mejor >= 3) ? mejor - 3 : 0, (mejor <= TRIM_MAX - 3) ? mejor + 3 : TRIM_MAX, mejor);
    e3_uart(mejor);
    e3b_brr(mejor);
    e2c_fase((mejor >= 1) ? mejor - 1 : 0, (mejor < TRIM_MAX) ? mejor + 1 : TRIM_MAX, mejor);

    /* Promedio movil de MONITOR_N ventanas: 8 s -> resolucion ~8 ppm con HSE/512 */
    printf("\r\n== Monitor: f_HSI con HSITRIM=%u, promedio de los ultimos %u s ==\r\n",
           mejor, MONITOR_N * GATE_MS / 1000);
    printf("(toca el chip o sopla aire tibio para ver la deriva termica)\r\n");
    esperar_ventana();
    while(1)
    {
        c = esperar_ventana();
        suma += c - anillo[i];
        anillo[i] = c;
        i = (i + 1) % MONITOR_N;
        if(llenas < MONITOR_N)
        {
            llenas++;
        }
        if(i % 2 == 0)
        {
            hz = hsi_hz(suma, llenas * GATE_MS);
            printf("f_HSI=%u Hz err=", (unsigned)hz);
            imprimir_pct(ppm_de(hz, HSI_VALUE));
            printf(" (%d ppm, %u s)\r\n", (int)ppm_de(hz, HSI_VALUE), llenas * GATE_MS / 1000);
            led_alternar(LED2_PIN);
        }
    }
}
