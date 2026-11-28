# Hand Trace — Program 2 (first ten steps)

Program 2 was chosen for the hand trace because its loop is short and shows
both a not-taken `JZ` and a taken `JMP` within the first ten steps.

Machine code used (from the Program 2 listing):

| Address | IR | Instruction |
|---|---|---|
| 00 | E000 | LDI R0, 0 |
| 01 | E101 | LDI R1, 1 |
| 02 | E208 | LDI R2, 8 |
| 03 | E301 | LDI R3, 1 |
| 04 | 4010 | ADD R0, R1 |
| 05 | 6120 | CMP R1, R2 |
| 06 | 8009 | JZ 9 |
| 07 | 4130 | ADD R1, R3 |
| 08 | 7004 | JMP 4 |

Rules applied: `LDI` does not change flags; `ADD` and `CMP` set Z from a zero
result and N from bit 15 of the 16-bit result; a not-taken jump costs 1 cycle
and a taken jump costs 2 cycles. The trace PC and IR are the values fetched
at the start of the step, while the registers, flags and cycles are the
values after execution. R4 to R7 stay 0 in these ten steps.

## Hand trace

| Step | PC | IR | Action | R0 | R1 | R2 | R3 | Z | N | Total cycles |
|---|---|---|---|---|---|---|---|---|---|---|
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

## Simulator's first ten trace steps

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

## Comparison

| Field checked | Result |
|---|---|
| PC | All 10 match |
| IR | All 10 match |
| R0 to R7 | All 10 match, including R4 to R7 remaining 0 |
| Z | All 10 match |
| N | All 10 match |
| Total cycles | All 10 match |

Every PC, IR, register, flag and cycle value in the hand trace matches the
simulator trace for the first ten steps.
