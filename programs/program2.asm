LDI R0, 0        ; R0 = running sum
LDI R1, 1        ; R1 = current number i
LDI R2, 8        ; R2 = N, the last number
LDI R3, 1        ; R3 = constant one for the increment
LOOP: ADD R0, R1 ; add i to the sum
      CMP R1, R2 ; compare i with N
      JZ DONE    ; if i == N, the sum is complete
      ADD R1, R3 ; i = i + 1 (no INC in this version)
      JMP LOOP   ; go back for the next i
DONE: ST R0, 250 ; store 36 at address 250
      HLT        ; stop
