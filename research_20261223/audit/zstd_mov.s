.text
.globl _forms
_forms:
  movl %esi, 0x38(%rsp)
  movl %ecx, 0x24(%rsp)
  movl %eax, 0x0c(%rsp)
  movw %si, (%r14)
  movw %r11w, (%r14)
