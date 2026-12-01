// Box.asm  -  Capstone Project, Part C
// K = 42
// Box: starts at row 42, is 20 rows tall,
//      width = 16 * ((42 mod 4) + 1) = 16 * 3 = 48 pixels = 3 words
//
// While any key is pressed -> black box.
// When no key is pressed   -> box is erased (white).
//
// To change the box, edit only these three numbers:
//   @42  -> starting row        (in START)
//   @20  -> height in rows      (in DRAWROWS)
//   @3   -> width in words      (in ROWLOOP)  (1 word = 16 pixels)

(MAIN)
    // ---- 1. Check the keyboard ----
    @KBD
    D=M
    @BLACK
    D;JNE          // key pressed -> colour = black
    @color
    M=0            // no key -> colour = white (0)
    @START
    0;JMP
(BLACK)
    @color
    M=-1           // -1 = 1111111111111111 = 16 black pixels

(START)
    // ---- 2. addr = SCREEN + 32 * startRow ----
    @SCREEN
    D=A
    @addr
    M=D            // addr = 16384
    @42            // START ROW (= K)
    D=A
    @r
    M=D            // r = 42  (rows still to skip)
(ROWSKIP)
    @r
    D=M
    @DRAWROWS
    D;JEQ          // all rows skipped -> start drawing
    @32
    D=A
    @addr
    M=D+M          // addr = addr + 32  (one row down)
    @r
    M=M-1
    @ROWSKIP
    0;JMP

(DRAWROWS)
    // ---- 3. Draw 20 rows ----
    @20            // HEIGHT in rows
    D=A
    @h
    M=D            // h = rows still to draw
(ROWLOOP)
    @h
    D=M
    @MAIN
    D;JEQ          // all rows done -> check keyboard again
    @3             // WIDTH in words (3 words = 48 pixels)
    D=A
    @w
    M=D            // w = words still to paint in this row
    @addr
    D=M
    @p
    M=D            // p = pointer to current word
(WORDLOOP)
    @w
    D=M
    @NEXTROW
    D;JEQ          // row finished
    @color
    D=M
    @p
    A=M
    M=D            // RAM[p] = color
    @p
    M=M+1          // next word to the right
    @w
    M=M-1
    @WORDLOOP
    0;JMP
(NEXTROW)
    @32
    D=A
    @addr
    M=D+M          // addr = start of next row
    @h
    M=M-1
    @ROWLOOP
    0;JMP
