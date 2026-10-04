# depurar_1c.gdb: paso 1c del estudio del reloj, recorrido de
# SetSysClockTo96_HSI() linea por linea con el depurador (CH32V203K8T6).
#
# Requisitos: el v1c compilado con `make` (usa obj/CH32V203K8T6.elf) y
# flasheado con `make flash`, y OpenOCD de MRS2 corriendo en otra terminal:
#     openocd-mrs2-riscv
# Uso, desde la carpeta del proyecto v1c:
#     riscv-none-embed-gdb -q -batch -x <ruta>/depurar_1c.gdb
# (GDB del toolchain de MRS2: /opt/wch/mounriver-studio-toolchain-riscv-gcc/bin/)
#
# Imprime los registros del reloj despues de cada linea, deja correr hasta
# main() y muestra la traza que guardo el propio programa. Al final compara
# la flash con el .elf: si dice MIS-MATCHED, hay un breakpoint pegado en la
# flash y hay que volver a hacer `make flash` (ver bitacora 2026-10-04).

set pagination off
set confirm off
file obj/CH32V203K8T6.elf
target extended-remote localhost:3333

# Reset con el nucleo detenido en el vector de reset (0x0). flushregs: GDB no
# sabe que el monitor cambio el pc, asi que hay que olvidar los registros viejos.
monitor reset halt
flushregs

# regs: RCC_CTLR (0x40021000), RCC_CFGR0 (0x40021004), EXTEN_CTR (0x40023800)
# y los bits que cambian en esta funcion.
define regs
  printf "    CTLR=0x%08x  CFGR0=0x%08x  EXTEN_CTR=0x%08x  |  PLLON=%d PLLRDY=%d SW=%d SWS=%d PLLSRC=%d HSIPRE=%d\n", *(unsigned*)0x40021000, *(unsigned*)0x40021004, *(unsigned*)0x40023800, (*(unsigned*)0x40021000>>24)&1, (*(unsigned*)0x40021000>>25)&1, (*(unsigned*)0x40021004)&3, ((*(unsigned*)0x40021004)>>2)&3, ((*(unsigned*)0x40021004)>>16)&1, ((*(unsigned*)0x40023800)>>4)&1
end

# Primera linea de SetSysClockTo96_HSI(): el traza("0 inicio ...").
hbreak system_ch32v20x.c:900
continue
delete
echo \n=== detenido al entrar a SetSysClockTo96_HSI() ===\n

# Avanza con next hasta el comienzo de la ultima linea (936, traza 7).
# Se compara con la direccion de esa linea en vez de contar pasos: un next de
# mas sale de la funcion.
info line system_ch32v20x.c:936
set $fin = $_
while $pc != $fin
  info line *$pc
  regs
  next
end
info line *$pc
regs

# Deja terminar SystemInit() y para al entrar a main().
echo \n=== traza que guardo el propio programa en esta corrida ===\n
hbreak main
continue
delete
print traza_n
print espera_pllrdy
print espera_sws
set $k = 0
while $k < traza_n
  printf "  %-34s CTLR=0x%08x CFGR0=0x%08x\n", traza_reloj[$k].paso, traza_reloj[$k].ctlr, traza_reloj[$k].cfgr0
  set $k = $k + 1
end

# Revisa que no haya quedado ningun breakpoint escrito en la flash.
echo \n=== flash contra el .elf ===\n
compare-sections .text

# Suelta el chip sin borrar nada (con detach, este GDB 8.3 se cae al salir).
# El chip puede quedar detenido: para que vuelva a correr solo, cerrar
# OpenOCD y hacer `openocd-mrs2-riscv -c init -c wlink_reset_resume -c exit`.
disconnect
quit
