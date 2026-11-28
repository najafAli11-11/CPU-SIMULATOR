LDI R0, 0        ; R0 = running sum
LDI R1, 0        ; R1 = counter i, starts at 0
LDI R2, 8        ; R2 = N
LOOP: INC R1     ; i = i + 1, so i runs from 1 to 8
      ADD R0, R1 ; add i to the sum
      CMP R1, R2 ; compare i with N
      JNZ LOOP   ; keep looping until i == N
      ST R0, 250 ; store 36 at address 250
      HLT        ; stop
