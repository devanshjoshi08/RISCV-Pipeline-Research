OUTPUT_ARCH(riscv)
ENTRY(_start)

MEMORY {
    RAM (rwx) : ORIGIN = 0x80000000, LENGTH = 0x00034000
}

SECTIONS {
    . = ORIGIN(RAM);
    .text : ALIGN(16) {
        KEEP(*(.text.init))
        *(.text .text.*)
    } > RAM
    .rodata : ALIGN(16) { *(.rodata .rodata.* .srodata .srodata.*) } > RAM
    .data : ALIGN(16) { *(.data .data.* .sdata .sdata.*) } > RAM
    .bss (NOLOAD) : ALIGN(16) {
        __bss_start = .;
        *(.bss .bss.* .sbss .sbss.* COMMON)
        __bss_end = .;
    } > RAM
    __image_end = .;
    __global_pointer$ = __bss_start + 0x800;
    __stack_top = 0x8003e000;
    ASSERT(__image_end <= ORIGIN(RAM) + LENGTH(RAM), "benchmark image exceeds reserved program/data region")
}
