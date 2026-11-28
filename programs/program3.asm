DATA 128: 123, 82, 25, 8, 205, 60, 25, 7 ; the eight array values
LDI R1, 128      ; R1 = address of the first array element
LDX R2, R1       ; R2 = current smallest = array[0]
LDI R3, 136      ; R3 = address just after the array
INC R1           ; move to the second element
LOOP: LDX R4, R1 ; R4 = current array element
      CMP R4, R2 ; compare element with current smallest
      JZ NEXT    ; equal, so no change
      JN KEEP    ; negative result means the element is smaller
      JMP NEXT   ; element is larger, so no change
KEEP: MOV R2, R4 ; update the smallest
NEXT: INC R1     ; move to the next array address
      CMP R1, R3 ; have we passed the last element?
      JNZ LOOP   ; if not, check the next element
      LDI R5, 251 ; R5 = answer address
      STX R2, R5  ; store 7 at address 251
      HLT         ; stop
