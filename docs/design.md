# Design Document — Group 5

## Group
Syed Najaf Haider (123) and Muhammad Ibrahim (082).  a = 123, b = 82, S = 0.

## Group parameters
| Parameter | Rule | Value |
|---|---|---|
| T | a + b + S | 205 |
| Opcode key K | T mod 16 (hex) | D |
| Assigned extra instruction | row (T mod 7) | row 2: AND rd, rs |
| Program 2 | option (T mod 5) | option 0: sum of 1 to N |
| Program 3 | option ((T + b) mod 5) | option 2: smallest element |
| Loop count N | 5 + (a mod 6) | 8 |
| Memory cost M | 2 + (b mod 3) cycles | 3 |

## Opcode table (HLT = K, +1 per instruction, F wraps to 0)
| Instruction | Code | Instruction | Code | Instruction | Code | Instruction | Code |
|---|---|---|---|---|---|---|---|
| HLT | D | LDX | 1 | SUB | 5 | JNZ | 9 |
| LDI | E | STX | 2 | CMP | 6 | JN | A |
| LD | F | MOV | 3 | JMP | 7 | AND | B |
| ST | 0 | ADD | 4 | JZ | 8 | INC | C |

## Instruction formats (four hex digits)
- Register: opcode, rd, rs, 0 — LDX, STX, MOV, ADD, SUB, CMP, AND, INC
- Immediate: opcode, rd, 8-bit value or address — LDI, LD, ST
- Jump: opcode, 0, 8-bit address — JMP, JZ, JNZ, JN
- HLT: opcode, 000

## Self-designed instruction: INC rd
- Format: register format with the rs digit 0: opcode, rd, 0, 0.
- Meaning: rd = rd + 1.
- Flags: Z and N are updated, as for ADD.
- Why: the loops need a counter or index step. INC does it in one
  instruction, replacing an LDI of 1 plus an ADD, so loops are shorter
  and take fewer cycles. Example: INC R1 = C100.

## Hand conversion of Program 1 (DATA 128: 123, 82)
| Address | Assembly | How it is built | Machine code |
|---|---|---|---|
| 00 | LD R1, 128 | opcode F, rd = 1, address 80 | F180 |
| 01 | LD R2, 129 | opcode F, rd = 2, address 81 | F281 |
| 02 | MOV R3, R1 | opcode 3, rd = 3, rs = 1, 0 | 3310 |
| 03 | ADD R3, R2 | opcode 4, rd = 3, rs = 2, 0 | 4320 |
| 04 | ST R3, 200 | opcode 0, rd = 3, address C8 | 03C8 |
| 05 | SUB R1, R2 | opcode 5, rd = 1, rs = 2, 0 | 5120 |
| 06 | ST R1, 201 | opcode 0, rd = 1, address C9 | 01C9 |
| 07 | HLT | opcode D, then 000 | D000 |

Hand count: 8 instructions. LD, LD, ST, ST are memory ops at 3 cycles each
(12), the other four at 1 cycle (4): 16 cycles, CPI = 2.0, 4 memory
accesses. Results: memory[200] = 205, memory[201] = 41.
