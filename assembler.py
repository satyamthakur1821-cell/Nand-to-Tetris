"""
Hack Assembler  -  Capstone Project, Part B
K = 42  ->  K mod 3 = 0  ->  Extra feature: save all labels and variables
                              with their addresses in symbols.txt

Usage:   python assembler.py Prog.asm
Output:  Prog.hack  (and symbols.txt in the same folder)
"""

import sys
import os

# ---------------------------------------------------------------
# Lookup tables (from the Hack machine-language spec)
# ---------------------------------------------------------------

# comp part: a-bit + 6 c-bits  (7 bits total)
COMP = {
    "0":   "0101010", "1":   "0111111", "-1":  "0111010",
    "D":   "0001100", "A":   "0110000", "!D":  "0001101",
    "!A":  "0110001", "-D":  "0001111", "-A":  "0110011",
    "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    # same as above but using M instead of A  (a-bit = 1)
    "M":   "1110000", "!M":  "1110001", "-M":  "1110011",
    "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101",
}

# jump part: 3 bits
JUMP = {
    "":    "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}

# Predefined symbols
PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576,
}
for i in range(16):
    PREDEFINED["R" + str(i)] = i


# ---------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------

def clean(line):
    """Remove comment and all spaces from a line."""
    if "//" in line:
        line = line[:line.index("//")]
    return line.replace(" ", "").replace("\t", "").strip()


def dest_bits(dest):
    """dest can be any mix of A, D, M (e.g. 'AM', 'MD').
    Bits are in order  A D M."""
    a = "1" if "A" in dest else "0"
    d = "1" if "D" in dest else "0"
    m = "1" if "M" in dest else "0"
    return a + d + m


def to_16_bits(number):
    return format(number, "016b")


# ---------------------------------------------------------------
# Main assembler
# ---------------------------------------------------------------

def assemble(asm_path):
    with open(asm_path, encoding="utf-8", errors="replace") as f:
        raw_lines = f.readlines()

    symbols = dict(PREDEFINED)
    labels = {}        # only for symbols.txt
    variables = {}     # only for symbols.txt

    # ---------- First reading: clean lines, record labels ----------
    instructions = []          # only real instructions (no labels)
    for line in raw_lines:
        line = clean(line)
        if line == "":
            continue
        if line.startswith("(") and line.endswith(")"):
            name = line[1:-1]
            # label = address of the NEXT instruction
            symbols[name] = len(instructions)
            labels[name] = len(instructions)
        else:
            instructions.append(line)

    # ---------- Second reading: translate to 16 bits ----------
    next_variable = 16
    output = []
    for line in instructions:
        if line.startswith("@"):
            # ---- A-instruction ----
            value = line[1:]
            if value.isdigit():
                number = int(value)
            else:
                if value not in symbols:
                    # new variable -> next free RAM address
                    symbols[value] = next_variable
                    variables[value] = next_variable
                    next_variable += 1
                number = symbols[value]
            output.append(to_16_bits(number))
        else:
            # ---- C-instruction:  dest=comp;jump ----
            dest, jump = "", ""
            comp = line
            if "=" in comp:
                dest, comp = comp.split("=", 1)
            if ";" in comp:
                comp, jump = comp.split(";", 1)
            output.append("111" + COMP[comp] + dest_bits(dest) + JUMP[jump])

    # ---------- Write .hack file ----------
    hack_path = os.path.splitext(asm_path)[0] + ".hack"
    with open(hack_path, "w") as f:
        f.write("\n".join(output) + "\n")

    # ---------- Extra feature (K mod 3 = 0): symbols.txt ----------
    sym_path = os.path.join(os.path.dirname(os.path.abspath(asm_path)),
                            "symbols.txt")
    with open(sym_path, "w") as f:
        f.write("Symbol table for " + os.path.basename(asm_path) + "\n\n")
        f.write("LABELS (ROM address)\n")
        for name, addr in labels.items():
            f.write(f"{name:<30} {addr}\n")
        f.write("\nVARIABLES (RAM address)\n")
        for name, addr in variables.items():
            f.write(f"{name:<30} {addr}\n")

    print(f"Done: {hack_path}  ({len(output)} instructions)")
    print(f"Symbols saved in: {sym_path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python assembler.py Prog.asm")
        sys.exit(1)
    assemble(sys.argv[1])
