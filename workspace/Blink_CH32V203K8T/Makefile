# CLI build for CH32V203K8T6 (same flags as the MounRiver Studio template).
# Usage: make | make flash | make clean

TARGET    := CH32V203K8T6
TOOLCHAIN ?= /opt/wch/mounriver-studio-toolchain-riscv-gcc/bin
PREFIX    := $(TOOLCHAIN)/riscv-none-embed-
CC        := $(PREFIX)gcc
OBJCOPY   := $(PREFIX)objcopy
SIZE      := $(PREFIX)size
OPENOCD   ?= openocd-mrs2-riscv

BUILD := obj

SRCS := $(wildcard User/*.c Core/*.c Debug/*.c Peripheral/src/*.c)
ASMS := Startup/startup_ch32v20x_D6.S
OBJS := $(addprefix $(BUILD)/,$(SRCS:.c=.o) $(ASMS:.S=.o))

ARCH   := -march=rv32imac -mabi=ilp32 -msmall-data-limit=8 -msave-restore
CFLAGS := $(ARCH) -Os -g -fmessage-length=0 -fsigned-char -ffunction-sections \
          -fdata-sections -fno-common -Wunused -Wuninitialized \
          -IUser -ICore -IDebug -IPeripheral/inc -IStartup
LDFLAGS := $(ARCH) -T Ld/Link.ld -nostartfiles -Xlinker --gc-sections \
           -Wl,-Map,$(BUILD)/$(TARGET).map --specs=nano.specs --specs=nosys.specs

all: $(BUILD)/$(TARGET).hex
	@$(SIZE) $(BUILD)/$(TARGET).elf

$(BUILD)/%.o: %.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD)/%.o: %.S
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -x assembler-with-cpp -c $< -o $@

$(BUILD)/$(TARGET).elf: $(OBJS)
	$(CC) $(LDFLAGS) $^ -o $@

$(BUILD)/$(TARGET).hex: $(BUILD)/$(TARGET).elf
	$(OBJCOPY) -O ihex $< $@

flash: $(BUILD)/$(TARGET).hex
	$(OPENOCD) -c init -c halt -c "flash erase_sector wch_riscv 0 last" \
	  -c "program $< verify" -c wlink_reset_resume -c exit

clean:
	rm -rf $(BUILD)

.PHONY: all flash clean
