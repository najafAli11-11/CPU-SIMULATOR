org 100h              ; EMU8086 loads .com programs at offset 0100h.

MOV SI, OFFSET ARRAY  ; SI = address of the first array word.
MOV AX, [SI]          ; AX = current smallest = array[0].
MOV DI, OFFSET ARRAY + 16 ; DI = address after the last word (8 words = 16 bytes).
ADD SI, 2             ; Move to the second word.

SCAN_LOOP:            ; Top of the loop that tests one array word per pass.
CMP AX, [SI]          ; Compare current smallest with the next word.
JE SCAN_NEXT          ; Equal value: keep the current smallest.
JL SCAN_NEXT          ; AX < element: keep the current smallest.
MOV AX, [SI]          ; AX > element, so this word is the new smallest.

SCAN_NEXT:            ; Point reached before advancing the index.
ADD SI, 2             ; Move to the next word (words are 2 bytes).
CMP SI, DI            ; Have we passed the last word?
JNE SCAN_LOOP         ; If not, test the next word.

MOV RESULT3, AX       ; Copy the smallest from AX into a named memory variable.
RET                   ; Return to EMU8086.

ARRAY DW 123, 82, 25, 8, 205, 60, 25, 7 ; The eight test values.
RESULT3 DW 0          ; Named memory variable holding the answer, 7.
