"""Two-pass assembler for the Group 5 processor."""

try:
    # Works when this file is run directly as `python src/assembler.py`.
    from processor import opcodes
except ImportError:
    # Works when imported from the project root as `src.assembler`.
    from src.processor import opcodes


# Operand groups from docs/decisions.md (9). Keeping them in sets/tuples
# makes the Pass 2 encoding logic easy to follow.
IMMEDIATE_OPS = ("LDI", "LD", "ST")
REGISTER_OPS = ("LDX", "STX", "MOV", "ADD", "SUB", "CMP", "AND")
JUMP_OPS = ("JMP", "JZ", "JNZ", "JN")


def parse_register(token, line_no):
    """Return the register number for R0-R7, or raise a line-numbered error."""
    name = token.upper()
    if (len(name) != 2 or name[0] != "R" or not name[1].isdigit()
            or int(name[1]) > 7):
        raise ValueError(f"line {line_no}: bad register '{token}'")
    return int(name[1])


def parse_number(token, line_no, low, high, what):
    """Parse a decimal number in [low, high], or raise a line-numbered error."""
    try:
        value = int(token, 10)
    except ValueError:
        raise ValueError(f"line {line_no}: invalid {what} '{token}'")
    if not low <= value <= high:
        raise ValueError(
            f"line {line_no}: {what} {value} out of range ({low} to {high})"
        )
    return value


def resolve_jump(token, labels, line_no):
    """Resolve a jump operand that is either a label or a decimal address."""
    if token.isidentifier():
        if token not in labels:
            raise ValueError(f"line {line_no}: undefined label '{token}'")
        return labels[token]
    return parse_number(token, line_no, 0, 255, "jump address")


def parse_data(text, line_no, data, listing):
    """Collect DATA values into memory and add a listing row for each word."""
    head, colon, tail = text.partition(":")
    parts = head.split()
    if colon != ":" or len(parts) != 2 or parts[0].upper() != "DATA":
        raise ValueError(f"line {line_no}: malformed DATA directive")

    start = parse_number(parts[1], line_no, 0, 255, "DATA address")
    raw_values = [item.strip() for item in tail.split(",")]
    if not raw_values or any(item == "" for item in raw_values):
        raise ValueError(f"line {line_no}: DATA needs at least one value")

    values = [parse_number(item, line_no, 0, 0xFFFF, "DATA value")
              for item in raw_values]
    for offset, value in enumerate(values):
        address = start + offset
        if address > 255:
            raise ValueError(f"line {line_no}: DATA address out of range")
        data[address] = value
        # The code column shows the 16-bit data word stored at this address.
        listing.append((address, f"{value:04X}", text))


def assemble(lines):
    """Assemble source lines into (words, data, listing).

    words   - machine-code words for instructions starting at address 0
    data    - dict of address -> value placed by DATA directives
    listing - rows of (address, 4-hex-digit code, source line), sorted by
              address, ready for print_listing()
    """
    labels = {}
    data = {}
    listing = []
    instructions = []  # (line number, cleaned source line)

    # Pass 1: strip comments, record labels, collect DATA values.
    for line_no, raw_line in enumerate(lines, 1):
        text = raw_line.split(";", 1)[0].strip()
        if not text:
            continue

        # A label may stand alone or share the line with an instruction.
        if ":" in text and not text.upper().startswith("DATA "):
            label, _, remainder = text.partition(":")
            label = label.strip()
            if not label.isidentifier():
                raise ValueError(f"line {line_no}: bad label '{label}'")
            if label in labels:
                raise ValueError(f"line {line_no}: duplicate label '{label}'")
            labels[label] = len(instructions)
            text = remainder.strip()
            if not text:
                continue

        if text.upper().startswith("DATA"):
            parse_data(text, line_no, data, listing)
            continue

        instructions.append((line_no, text))

    # Pass 2: encode every instruction using one of the three formats.
    words = []
    for line_no, text in instructions:
        fields = text.replace(",", " ").split()
        mnemonic = fields[0].upper()
        if mnemonic not in opcodes:
            raise ValueError(f"line {line_no}: unknown mnemonic '{fields[0]}'")
        opcode = opcodes[mnemonic]

        if mnemonic == "HLT":
            if len(fields) != 1:
                raise ValueError(f"line {line_no}: HLT takes no operands")
            word = opcode << 12

        elif mnemonic in IMMEDIATE_OPS:
            if len(fields) != 3:
                raise ValueError(
                    f"line {line_no}: {mnemonic} needs rd and value/address"
                )
            rd = parse_register(fields[1], line_no)
            value = parse_number(fields[2], line_no, 0, 255, "value/address")
            word = (opcode << 12) | (rd << 8) | value

        elif mnemonic in REGISTER_OPS:
            if len(fields) != 3:
                raise ValueError(f"line {line_no}: {mnemonic} needs rd and rs")
            rd = parse_register(fields[1], line_no)
            rs = parse_register(fields[2], line_no)
            word = (opcode << 12) | (rd << 8) | (rs << 4)

        elif mnemonic == "INC":
            if len(fields) != 2:
                raise ValueError(f"line {line_no}: INC needs one register")
            rd = parse_register(fields[1], line_no)
            # INC uses the register format with the rs digit fixed at 0.
            word = (opcode << 12) | (rd << 8)

        elif mnemonic in JUMP_OPS:
            if len(fields) != 2:
                raise ValueError(f"line {line_no}: {mnemonic} needs one target")
            address = resolve_jump(fields[1], labels, line_no)
            word = (opcode << 12) | address

        words.append(word)
        listing.append((len(words) - 1, f"{word:04X}", text))

    listing.sort(key=lambda row: row[0])
    return words, data, listing


def print_listing(listing):
    """Print address (2 hex digits), machine code (4 hex digits), source."""
    for address, code, source in listing:
        print(f"{address:02X}  {code}  {source}")
