LDI R0, 207      ; R0 = 11001111b
LDI R1, 15       ; R1 = 00001111b, the mask
AND R0, R1       ; R0 = 00001111b = 15; flags are unchanged
ST R0, 200       ; store 15 at address 200
HLT              ; stop
