# EMU8086 Instruction Comparison

Counts use the rule in `docs/decisions.md` 19: 8086 and custom-assembly
counts are source instruction lines, while the simulator count is the number
of instructions actually executed. `org`, labels, comments and `DW` data are
not counted as source instructions. `RET` and `HLT` are counted.

| Program | EMU8086 source instructions | Custom assembly source instructions | Instructions executed by my simulator |
|---|---:|---:|---:|
| Program 2 | 11 | 11 | 44 |
| Program 3 | 13 | 16 | 63 |

## Hand check of the 8086 logic

### Program 2

`AX` is the running sum, `BX` is the current number `i`, `CX` is `N = 8`, and
`DX` is the constant one. Each pass executes `ADD AX, BX`; after the pass it
compares `BX` with `CX` and stops when `i = 8`. The values added are
`1, 2, 3, 4, 5, 6, 7, 8`, so `AX = 36` and `MOV RESULT2, AX` stores 36.

### Program 3

`SI` points at the first word of `ARRAY`, `DI` points just past the last word,
and `AX` holds the current smallest value. The loop uses `CMP AX, [SI]`:
`JE` and `JL` skip the update when the array word is equal to or larger than
`AX`; otherwise `MOV AX, [SI]` makes that word the new smallest. The smallest
sequence is `123 -> 82 -> 25 -> 8 -> 7`; the later values `205, 60, 25` do not
replace 7. Therefore `AX = 7` and `MOV RESULT3, AX` stores 7.

## Why the counts differ

Program 2 has the same source-instruction count in both languages because both
versions need four setup instructions, an add, a compare, a loop-continuation
pair, an increment, a store and an ending instruction. The executed count is
44 because the loop body repeats for all eight values.

Program 3 is shorter in 8086 source because 8086 can compare a register
directly with memory (`CMP AX, [SI]`) and can use conditional jumps such as
`JE`, `JL` and `JNE`. My processor has only 16 instructions, register-format
operands with one register per operand, and 8-bit immediates, so it needs a
separate `LDX` into `R4`, then `CMP`, `JN`, `JMP NEXT` and `MOV R2, R4`. Its 16
source instructions execute 63 times because the array loop has eight
elements and several instructions repeat on every element.

## EMU8086 screenshots

### Program 2

![](../screenshots/emu8086_program2.png)

AX = 0024h = 36 decimal (BX = 8, CX = 8, DX = 1); the
variables window shows RESULT2 = 0024h = 36.

### Program 3

![](../screenshots/emu8086_program3.png)

AX = 0007h = 7; SI = DI = 012Eh, so the loop stopped exactly
at ARRAY + 16; the variables window shows RESULT3 = 0007h = 7.
