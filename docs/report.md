# Lab Project Report — Group 5

## 1. Group and parameters

Group 5 consists of Syed Najaf Haider (123) and Muhammad Ibrahim (082). The
member order was chosen so that `a = 123` and `b = 82`. S = 0.

| Parameter | Rule | Value |
|---|---|---|
| T | a + b + S | 205 |
| Opcode key K | T mod 16, in hex | D |
| Assigned extra instruction | row (T mod 7) | row 2: `AND rd, rs` |
| Program 2 | option (T mod 5) | option 0: sum of 1 to N |
| Program 3 | option ((T + b) mod 5) | option 2: smallest element |
| Loop count N | 5 + (a mod 6) | 8 |
| Memory cost M | 2 + (b mod 3) cycles | 3 |

Program 3 uses the array `[123, 82, 25, 8, 205, 60, 25, 7]`, which is
`[a, b, 25, N, a+b, 60, 25, 7]`.

## 2. Processor design

The processor is 16-bit. It has eight general-purpose registers `R0` to `R7`,
a program counter `PC`, an instruction register `IR`, 256 memory words, and
two flags, `Z` and `N`. Programs start at address 0 and DATA is placed from
address 128 upward. Arithmetic wraps to 16 bits.

Flags: `Z = 1` when the 16-bit result is zero, and `N = 1` when bit 15 of the
16-bit result is 1. Only `ADD`, `SUB`, `CMP` and `INC` change flags. `AND`
does not change flags.

Instruction formats, each written as four hex digits:

- Register: `op<<12 | rd<<8 | rs<<4`
- Immediate: `op<<12 | rd<<8 | value` where value is an 8-bit value or address
- Jump: `op<<12 | address`
- `HLT` uses the opcode with the remaining three digits set to 0.

Opcode table with `K = D`:

| Instruction | Code | Instruction | Code | Instruction | Code | Instruction | Code |
|---|---|---|---|---|---|---|---|
| HLT | D | LDX | 1 | SUB | 5 | JNZ | 9 |
| LDI | E | STX | 2 | CMP | 6 | JN | A |
| LD | F | MOV | 3 | JMP | 7 | AND | B |
| ST | 0 | ADD | 4 | JZ | 8 | INC | C |

The self-designed instruction is `INC rd`. It uses the register format with
the `rs` digit fixed to 0: `op<<12 | rd<<8`. It means `rd = rd + 1` and
updates `Z` and `N` like `ADD`. It was chosen because the loop programs need a
counter or index step; one `INC` replaces an `LDI` of 1 plus an `ADD`, so the
optimized loop uses fewer instructions and cycles. For example, `INC R1` is
`C100`.

Cycle costs: `LD`, `ST`, `LDX` and `STX` cost `M = 3` cycles because they
access memory. A taken jump costs 2 cycles. Every other instruction,
including a jump that is not taken, `AND` and `INC`, costs 1 cycle.

## 3. Assembler and hand conversion of Program 1

The assembler is two-pass. Pass 1 removes comments and blank lines, records
labels with the address of the next instruction, and collects DATA values.
Pass 2 encodes each instruction into one 16-bit word using the register,
immediate or jump format, resolving jump labels to addresses. The printed
listing gives address, four-hex-digit machine code and source line.

Hand conversion of Program 1 compared with assembler output:

| Address | Assembly | Hand machine code | Assembler machine code |
|---|---|---|---|
| 00 | LD R1, 128 | F180 | F180 |
| 01 | LD R2, 129 | F281 | F281 |
| 02 | MOV R3, R1 | 3310 | 3310 |
| 03 | ADD R3, R2 | 4320 | 4320 |
| 04 | ST R3, 200 | 03C8 | 03C8 |
| 05 | SUB R1, R2 | 5120 | 5120 |
| 06 | ST R1, 201 | 01C9 | 01C9 |
| 07 | HLT | D000 | D000 |

All eight instruction words match. The assembler listing also shows the DATA
words at addresses 80 and 81:

```text
00  F180  LD R1, 128
01  F281  LD R2, 129
02  3310  MOV R3, R1
03  4320  ADD R3, R2
04  03C8  ST R3, 200
05  5120  SUB R1, R2
06  01C9  ST R1, 201
07  D000  HLT
80  007B  DATA 128: 123, 82
81  0052  DATA 128: 123, 82
```

## 4. Simulator and traces

The simulator loads the assembler's machine-code words into memory from
address 0 and DATA values at their addresses. It then repeatedly fetches
`IR = memory[PC]` and advances `PC`, decodes only the four-hex-digit word, and
executes it until `HLT`. It never reads the assembly text during execution.

At startup the simulator printed:

```text
Group 5
Syed Najaf Haider (123)
Muhammad Ibrahim (082)
```

The trace line format is `step`, fetched `PC`, fetched `IR`, decoded
instruction, `R0..R7`, `Z`, `N` and total cycles. The registers, flags and
cycle total are the values after the step executes. Full Program 1 trace:

```text
step=01 PC=00 IR=F180 LD R1, 128   R0..R7=0,123,0,0,0,0,0,0 Z=0 N=0 cycles=3
step=02 PC=01 IR=F281 LD R2, 129   R0..R7=0,123,82,0,0,0,0,0 Z=0 N=0 cycles=6
step=03 PC=02 IR=3310 MOV R3, R1   R0..R7=0,123,82,123,0,0,0,0 Z=0 N=0 cycles=7
step=04 PC=03 IR=4320 ADD R3, R2   R0..R7=0,123,82,205,0,0,0,0 Z=0 N=0 cycles=8
step=05 PC=04 IR=03C8 ST R3, 200   R0..R7=0,123,82,205,0,0,0,0 Z=0 N=0 cycles=11
step=06 PC=05 IR=5120 SUB R1, R2   R0..R7=0,41,82,205,0,0,0,0 Z=0 N=0 cycles=12
step=07 PC=06 IR=01C9 ST R1, 201   R0..R7=0,41,82,205,0,0,0,0 Z=0 N=0 cycles=15
step=08 PC=07 IR=D000 HLT          R0..R7=0,41,82,205,0,0,0,0 Z=0 N=0 cycles=16
```

## 5. Programs and results

Final memory values from the simulator runs:

| Program | Final memory value |
|---|---|
| Program 1 | memory[200] = 205, memory[201] = 41 |
| Program 2 | memory[250] = 36 |
| Program 3 | memory[251] = 7 |
| Program 2 optimized | memory[250] = 36 |
| AND demo | memory[200] = 15 |

Machine-code listings from the assembler:

Program 1:

```text
00  F180  LD R1, 128
01  F281  LD R2, 129
02  3310  MOV R3, R1
03  4320  ADD R3, R2
04  03C8  ST R3, 200
05  5120  SUB R1, R2
06  01C9  ST R1, 201
07  D000  HLT
80  007B  DATA 128: 123, 82
81  0052  DATA 128: 123, 82
```

Program 2:

```text
00  E000  LDI R0, 0
01  E101  LDI R1, 1
02  E208  LDI R2, 8
03  E301  LDI R3, 1
04  4010  ADD R0, R1
05  6120  CMP R1, R2
06  8009  JZ DONE
07  4130  ADD R1, R3
08  7004  JMP LOOP
09  00FA  ST R0, 250
0A  D000  HLT
```

Program 3:

```text
00  E180  LDI R1, 128
01  1210  LDX R2, R1
02  E388  LDI R3, 136
03  C100  INC R1
04  1410  LDX R4, R1
05  6420  CMP R4, R2
06  800A  JZ NEXT
07  A009  JN KEEP
08  700A  JMP NEXT
09  3240  MOV R2, R4
0A  C100  INC R1
0B  6130  CMP R1, R3
0C  9004  JNZ LOOP
0D  E5FB  LDI R5, 251
0E  2250  STX R2, R5
0F  D000  HLT
80  007B  DATA 128: 123, 82, 25, 8, 205, 60, 25, 7
81  0052  DATA 128: 123, 82, 25, 8, 205, 60, 25, 7
82  0019  DATA 128: 123, 82, 25, 8, 205, 60, 25, 7
83  0008  DATA 128: 123, 82, 25, 8, 205, 60, 25, 7
84  00CD  DATA 128: 123, 82, 25, 8, 205, 60, 25, 7
85  003C  DATA 128: 123, 82, 25, 8, 205, 60, 25, 7
86  0019  DATA 128: 123, 82, 25, 8, 205, 60, 25, 7
87  0007  DATA 128: 123, 82, 25, 8, 205, 60, 25, 7
```

Program 2 optimized:

```text
00  E000  LDI R0, 0
01  E100  LDI R1, 0
02  E208  LDI R2, 8
03  C100  INC R1
04  4010  ADD R0, R1
05  6120  CMP R1, R2
06  9003  JNZ LOOP
07  00FA  ST R0, 250
08  D000  HLT
```

AND demo:

```text
00  E0CF  LDI R0, 207
01  E10F  LDI R1, 15
02  B010  AND R0, R1
03  00C8  ST R0, 200
04  D000  HLT
```

## 6. Performance metrics

`CPI = total cycles / instructions executed`. The values below came from the
simulator runs and `python src/visualize.py`.

| Program | Instructions | Cycles | CPI | Memory accesses |
|---|---:|---:|---:|---:|
| Program 1 | 8 | 16 | 2.000 | 4 |
| Program 2 | 44 | 54 | 1.227 | 1 |
| Program 3 | 63 | 94 | 1.492 | 9 |
| Program 2 optimized | 37 | 46 | 1.243 | 1 |
| AND demo | 5 | 7 | 1.400 | 1 |

![Total cycles per program](../output/cycles_programs.png)

The first bar chart compares cycles for Programs 1, 2 and 3 at `M = 3`: 16,
54 and 94. Program 3 costs most because its run executed 63 instructions and
made 9 memory accesses, more than Program 1 with 4 and Program 2 with 1.

![Original versus optimized Program 2](../output/cycles_original_vs_optimized.png)

INC replaces "ADD R1, R3" one for one and removes the setup "LDI R3, 1";
the loop is also reordered (count from 0, INC first, one JNZ at the bottom),
which removes the JZ + JMP pair. Together this gives 37 instead of 44
instructions and 46 instead of 54 cycles. CPI rises slightly (1.227 to
1.243) because the removed instructions were 1-cycle ones.

![Instruction mix for Program 1](../output/mix_program1.png)

The Program 1 pie chart shows `LD 2, MOV 1, ADD 1, ST 2, SUB 1, HLT 1`. Its
four memory operations explain why its CPI is 2.000 even though it has only 8
instructions.

![Instruction mix for Program 2](../output/mix_program2.png)

The Program 2 pie chart shows `LDI 4, ADD 15, CMP 8, JZ 8, JMP 7, ST 1, HLT 1`.
Most instructions come from the repeated loop body, with one store after the
loop finishes.

![Instruction mix for Program 3](../output/mix_program3.png)

The Program 3 pie chart shows `LDI 3, LDX 8, INC 8, CMP 14, JZ 7, JN 7, MOV 4,
JNZ 7, JMP 3, STX 1, HLT 1`. The array scan repeats loading, comparing,
branching and moving values, which is why this program has the highest
instruction and cycle counts.

![Cycles versus memory cost](../output/cycles_vs_memory_cost.png)

The line graph reruns Programs 1 to 3 with `M = 1` to `5`. Program 1 goes from
8 to 24 cycles, Program 2 from 52 to 56, and Program 3 from 76 to 112. The
lines rise because each memory operation costs `M` cycles: the increase per
step is 4 for Program 1, 1 for Program 2 and 9 for Program 3, matching their
memory-access counts.

## 7. Hand trace comparison

The first ten steps of Program 2 were traced by hand. The ten-step table from
`docs/hand_trace.md` is:

| Step | PC | IR | Action | R0 | R1 | R2 | R3 | Z | N | Total cycles |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 00 | E000 | LDI R0, 0: R0 = 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| 2 | 01 | E101 | LDI R1, 1: R1 = 1 | 0 | 1 | 0 | 0 | 0 | 0 | 2 |
| 3 | 02 | E208 | LDI R2, 8: R2 = 8 | 0 | 1 | 8 | 0 | 0 | 0 | 3 |
| 4 | 03 | E301 | LDI R3, 1: R3 = 1 | 0 | 1 | 8 | 1 | 0 | 0 | 4 |
| 5 | 04 | 4010 | ADD R0, R1: R0 = 0 + 1 = 1 | 1 | 1 | 8 | 1 | 0 | 0 | 5 |
| 6 | 05 | 6120 | CMP R1, R2: 1 - 8 = FFF9, flags only | 1 | 1 | 8 | 1 | 0 | 1 | 6 |
| 7 | 06 | 8009 | JZ 9: Z = 0, so not taken, PC = 07 | 1 | 1 | 8 | 1 | 0 | 1 | 7 |
| 8 | 07 | 4130 | ADD R1, R3: R1 = 1 + 1 = 2 | 1 | 2 | 8 | 1 | 0 | 0 | 8 |
| 9 | 08 | 7004 | JMP 4: taken, PC = 04 | 1 | 2 | 8 | 1 | 0 | 0 | 10 |
| 10 | 04 | 4010 | ADD R0, R1: R0 = 1 + 2 = 3 | 3 | 2 | 8 | 1 | 0 | 0 | 11 |

Simulator's first ten trace steps:

```text
step=01 PC=00 IR=E000 LDI R0, 0    R0..R7=0,0,0,0,0,0,0,0 Z=0 N=0 cycles=1
step=02 PC=01 IR=E101 LDI R1, 1    R0..R7=0,1,0,0,0,0,0,0 Z=0 N=0 cycles=2
step=03 PC=02 IR=E208 LDI R2, 8    R0..R7=0,1,8,0,0,0,0,0 Z=0 N=0 cycles=3
step=04 PC=03 IR=E301 LDI R3, 1    R0..R7=0,1,8,1,0,0,0,0 Z=0 N=0 cycles=4
step=05 PC=04 IR=4010 ADD R0, R1   R0..R7=1,1,8,1,0,0,0,0 Z=0 N=0 cycles=5
step=06 PC=05 IR=6120 CMP R1, R2   R0..R7=1,1,8,1,0,0,0,0 Z=0 N=1 cycles=6
step=07 PC=06 IR=8009 JZ 9         R0..R7=1,1,8,1,0,0,0,0 Z=0 N=1 cycles=7
step=08 PC=07 IR=4130 ADD R1, R3   R0..R7=1,2,8,1,0,0,0,0 Z=0 N=0 cycles=8
step=09 PC=08 IR=7004 JMP 4        R0..R7=1,2,8,1,0,0,0,0 Z=0 N=0 cycles=10
step=10 PC=04 IR=4010 ADD R0, R1   R0..R7=3,2,8,1,0,0,0,0 Z=0 N=0 cycles=11
```

Comparison against the simulator's first ten trace steps: PASS. All 10 `PC`,
`IR`, `R0` to `R7`, `Z`, `N` and total-cycle values match. `R4` to `R7` remain
0 in these ten steps.

## 8. EMU8086 comparison

Instruction counts use source instruction lines for EMU8086 and custom
assembly, and executed instructions for the simulator. `org`, labels, comments
and `DW` data are not counted; `RET` and `HLT` are counted.

| Program | EMU8086 source instructions | Custom assembly source instructions | Instructions executed by simulator |
|---|---:|---:|---:|
| Program 2 | 11 | 11 | 44 |
| Program 3 | 13 | 16 | 63 |

Program 2 has the same source-instruction count in both languages because
both versions need setup, an add, a compare, a loop-continuation pair, an
increment, a store and an ending instruction. The simulator's executed count
is 44 because the loop body repeats for all eight values.

Program 3 is shorter in 8086 source because 8086 can compare a register
directly with memory and use conditional jumps such as `JE`, `JL` and `JNE`.
The custom processor needs a separate `LDX` into `R4`, then `CMP`, `JN`, `JMP
NEXT` and `MOV R2, R4`. Its 16 source instructions execute 63 times because
the array loop has eight elements and several instructions repeat on every
element.

![Program 2 in EMU8086](../screenshots/emu8086_program2.png)

AX = 0024h = 36 decimal (BX = 8, CX = 8, DX = 1); the
variables window shows RESULT2 = 0024h = 36.

![Program 3 in EMU8086](../screenshots/emu8086_program3.png)

AX = 0007h = 7; SI = DI = 012Eh, so the loop stopped exactly
at ARRAY + 16; the variables window shows RESULT3 = 0007h = 7.

## 9. Conclusion

The report covers the group parameters, processor design, two-pass assembler,
machine-code conversion, simulator traces, program results, performance
metrics, graphs, hand trace and EMU8086 comparison. The simulator produced the
required results: Program 1 stored 205 and 41, Program 2 stored 36, Program 3
stored 7, optimized Program 2 stored 36, and the AND demo stored 15. The hand
trace matched the simulator for all ten checked steps, and the EMU8086 runs
confirmed the Program 2 and Program 3 answers.
