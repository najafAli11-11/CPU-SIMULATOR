"""Processor model for Group 5 (CSL-327 lab project)."""

# Group parameters from the brief. They must appear in the code as well as
# in the design document and report.
a = 123
b = 82
S = 0
T = a + b + S          # 205
K = T % 16             # 0xD, the opcode key for this group

# The fourteen instructions that are identical for every group, in the
# order used by the brief's opcode assignment rule.
MANDATORY = [
    "HLT", "LDI", "LD", "ST", "LDX", "STX", "MOV",
    "ADD", "SUB", "CMP", "JMP", "JZ", "JNZ", "JN",
]

# T mod 7 = 2, so row 2 of the extra-instruction table is AND.
# INC is the instruction designed by this group.
EXTRA = "AND"
SELF_DESIGNED = "INC"
ALL = MANDATORY + [EXTRA, SELF_DESIGNED]

# HLT receives opcode K. Every later instruction adds one to the previous
# opcode and wraps from F back to 0.
opcodes = {name: (K + i) % 16 for i, name in enumerate(ALL)}

# Processor state, modelled with arrays and dictionaries as in the brief.
registers = [0] * 8        # R0 to R7, each a 16-bit word
memory = [0] * 256         # 256 words; program at 0, data from 128 upward
flags = {"Z": 0, "N": 0}   # only two flags exist on this processor
pc = 0                     # program counter
