org 100h              ; EMU8086 loads .com programs at offset 0100h.

MOV AX, 0             ; AX = running sum, initially 0.
MOV BX, 1             ; BX = current number i, initially 1.
MOV CX, 8             ; CX = N, the last number to add.
MOV DX, 1             ; DX = constant one for the increment.

SUM_LOOP:             ; Top of the loop that adds one i per pass.
ADD AX, BX            ; Add the current i to the running sum.
CMP BX, CX            ; Compare i with N.
JE SUM_DONE           ; If i == N, the sum is complete.
ADD BX, DX            ; i = i + 1, matching the custom processor program.
JMP SUM_LOOP          ; Repeat for the next i.

SUM_DONE:             ; Point reached when the answer is complete.
MOV RESULT2, AX       ; Copy the answer from AX into a named memory variable.
RET                   ; Return to EMU8086.

RESULT2 DW 0          ; Named memory variable holding the answer, 36.
