# Decisions (the brief is silent on these)

## Design
1. Member order: Syed Najaf Haider (123) is first, so a = 123, b = 82.
2. INC uses the register format with the rs digit 0: op<<12 | rd<<8.
3. INC updates Z and N, same as ADD (the brief lets the group state this).
4. AND does not change flags (the brief marks only ADD, SUB, CMP).

## Assembler syntax
5. `;` starts a comment. Blank lines are ignored.
6. A label is `name:` at the start of a line; it may share the line with an
   instruction. Its address is the address of the next instruction.
7. Mnemonics and register names are case-insensitive. Numbers are decimal.
8. Jump operands are a label or a decimal address.
9. Operand forms: HLT (none) | LDI/LD/ST rd, n | LDX/STX/MOV/ADD/SUB/CMP/AND
   rd, rs | INC rd | JMP/JZ/JNZ/JN label-or-address.

## Simulator and metrics
10. The trace shows the state at the start of each step (PC and IR as
    fetched) with the registers, flags and total cycles after executing it,
    matching the brief's worked-example trace.
11. HLT counts as one instruction and one cycle (as in the worked example).
12. Memory accesses = executed LD, ST, LDX, STX. Instruction fetches are not
    counted (the worked example counts one access for its one ST).

## Graphs
13. Bar charts: one for Programs 1 to 3, one for original vs optimized.
14. One pie chart per program for the instruction mix.
15. Line graph: total cycles for M = 1 to 5, one line per program.
16. Graphs are saved as PNG files in `output/` for the report.

## Programs
17. The optimized version is Program 2 (the brief allows 2 or 3).

## Verification
18. Program 2 was chosen for the hand trace because its first ten steps
   include a not-taken JZ and a taken JMP.
19. Instruction counts are compared as source instruction lines for EMU8086
   and the custom assembly, and as executed instruction counts for the
   simulator; org, labels, comments and DW data are not counted.

## Visualization option
20. `python src/visualize.py --show` also displays the same figures after
   saving them; without the flag, the script only writes PNG files.

## Simulator output
21. The simulator CLI prints the assembler listing after the startup header
   and prints changed memory addresses after the metrics; the addresses are
   found by comparing memory before and after the run.
