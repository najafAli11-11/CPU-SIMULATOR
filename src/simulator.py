"""Fetch/decode/execute simulator for the Group 5 processor, with counters."""

import sys

try:
    # Works when this file is run directly as `python src/simulator.py`.
    from processor import opcodes, registers, memory, flags, pc as initial_pc
    from assembler import assemble, print_listing
except ImportError:
    # Works when imported from the project root as `src.simulator`.
    from src.processor import opcodes, registers, memory, flags, pc as initial_pc
    from src.assembler import assemble, print_listing


# Machine code is decoded with this reverse table; the assembly text is
# never consulted by the simulator.
names = {code: name for name, code in opcodes.items()}

# Runtime state. The mutable processor structures are reset in load().
pc = initial_pc
ir = 0
cycles = 0
steps = 0
M = 3

# Phase 4 counters. They are reset with the other runtime state in load().
instructions = 0
memory_accesses = 0
mix = {}

JUMPS = ("JMP", "JZ", "JNZ", "JN")
MEMORY_OPS = ("LD", "ST", "LDX", "STX")


def print_startup():
    """Print the group and member numbers required at startup."""
    print("Group 5")
    print("Syed Najaf Haider (123)")
    print("Muhammad Ibrahim (082)")


def load(words, data, m=3):
    """Place machine code at address 0 and DATA at its addresses, then reset."""
    global pc, ir, cycles, steps, M, instructions, memory_accesses, mix

    registers[:] = [0] * 8
    memory[:] = [0] * 256
    flags.update({"Z": 0, "N": 0})

    for address, word in enumerate(words):
        memory[address] = word & 0xFFFF
    for address, value in data.items():
        memory[address] = value & 0xFFFF

    pc = 0
    ir = 0
    cycles = 0
    steps = 0
    M = m
    instructions = 0
    memory_accesses = 0
    mix = {}


def set_flags(result):
    """Set Z and N from a 16-bit result, as ADD/SUB/CMP/INC do."""
    result &= 0xFFFF
    flags["Z"] = 1 if result == 0 else 0
    flags["N"] = 1 if (result >> 15) & 1 else 0


def instruction_text(op, rd, rs, value):
    """Render the decoded machine-code fields for the trace line."""
    if op == "HLT":
        return "HLT"
    if op in ("LDI", "LD", "ST"):
        return f"{op} R{rd}, {value}"
    if op == "INC":
        return f"INC R{rd}"
    if op in JUMPS:
        return f"{op} {value}"
    return f"{op} R{rd}, R{rs}"


def step():
    """Execute one instruction from memory; return False when it is HLT."""
    global pc, ir, cycles, steps, instructions, memory_accesses, mix

    # Fetch: the trace must show this PC and IR, before PC is advanced.
    fetched_pc = pc
    ir = memory[fetched_pc]
    pc = (fetched_pc + 1) & 0xFF

    # Decode only the four-hex-digit word.
    opcode_digit = ir >> 12
    op = names.get(opcode_digit)
    if op is None:
        raise ValueError(f"unknown opcode {opcode_digit:X} in IR {ir:04X}")
    rd = (ir >> 8) & 0xF
    rs = (ir >> 4) & 0xF
    value = ir & 0xFF

    # Count the decoded instruction before executing it. HLT is included
    # here as the brief requires, and a memory op counts as one access.
    instructions += 1
    mix[op] = mix.get(op, 0) + 1
    if op in MEMORY_OPS:
        memory_accesses += 1

    taken_jump = False
    halted = False

    # Execute. Only ADD, SUB, CMP and INC change the flags.
    if op == "HLT":
        halted = True
    elif op == "LDI":
        registers[rd] = value
    elif op == "LD":
        registers[rd] = memory[value]
    elif op == "ST":
        memory[value] = registers[rd] & 0xFFFF
    elif op == "LDX":
        # The address register is 8-bit in this 256-word memory.
        registers[rd] = memory[registers[rs] & 0xFF]
    elif op == "STX":
        memory[registers[rs] & 0xFF] = registers[rd] & 0xFFFF
    elif op == "MOV":
        registers[rd] = registers[rs] & 0xFFFF
    elif op == "ADD":
        result = (registers[rd] + registers[rs]) & 0xFFFF
        registers[rd] = result
        set_flags(result)
    elif op == "SUB":
        result = (registers[rd] - registers[rs]) & 0xFFFF
        registers[rd] = result
        set_flags(result)
    elif op == "CMP":
        set_flags(registers[rd] - registers[rs])
    elif op == "JMP":
        taken_jump = True
        pc = value
    elif op == "JZ":
        taken_jump = flags["Z"] == 1
        if taken_jump:
            pc = value
    elif op == "JNZ":
        taken_jump = flags["Z"] == 0
        if taken_jump:
            pc = value
    elif op == "JN":
        taken_jump = flags["N"] == 1
        if taken_jump:
            pc = value
    elif op == "AND":
        registers[rd] = (registers[rd] & registers[rs]) & 0xFFFF
    elif op == "INC":
        result = (registers[rd] + 1) & 0xFFFF
        registers[rd] = result
        set_flags(result)

    # Cycle cost: memory ops use M, a taken jump costs 2, all else costs 1.
    if op in MEMORY_OPS:
        cycles += M
    elif taken_jump:
        cycles += 2
    else:
        cycles += 1

    steps += 1
    reg_text = ",".join(str(reg) for reg in registers)
    print(
        f"step={steps:02d} PC={fetched_pc:02X} IR={ir:04X} "
        f"{instruction_text(op, rd, rs, value):<12} "
        f"R0..R7={reg_text} Z={flags['Z']} N={flags['N']} "
        f"cycles={cycles}"
    )
    return not halted


def metrics_snapshot():
    """Return a copy of the Phase 4 counters from the most recent run."""
    cpi = cycles / instructions if instructions else 0.0
    return {
        "instructions": instructions,
        "cycles": cycles,
        "cpi": cpi,
        "memory_accesses": memory_accesses,
        "mix": dict(mix),
    }


def print_metrics():
    """Print the summary after the trace; the trace lines themselves do not change."""
    result = metrics_snapshot()
    mix_text = ", ".join(
        f"{name} {count}" for name, count in result["mix"].items()
    )
    print(
        f"instructions={result['instructions']} "
        f"cycles={result['cycles']} "
        f"CPI={result['cpi']:.3f} "
        f"memory_accesses={result['memory_accesses']}"
    )
    print(f"mix: {mix_text}")


def print_changed_memory(before):
    """Print memory words changed by the program, found by before/after compare."""
    changes = [
        f"memory[{address}]={memory[address]}"
        for address in range(len(memory))
        if memory[address] != before[address]
    ]
    print("memory: " + (" ".join(changes) if changes else "none"))


def run(words, data, m=3, listing=None):
    """Load and run machine code until HLT, printing trace and metrics."""
    print_startup()
    if listing is not None:
        print_listing(listing)
    load(words, data, m)
    memory_before = list(memory)
    while step():
        pass
    print_metrics()
    print_changed_memory(memory_before)
    return cycles


def main():
    """Command line: python src/simulator.py programs/program1.asm"""
    if len(sys.argv) != 2:
        print("usage: python src/simulator.py programs/program1.asm")
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as source:
        words, data, listing = assemble(source.readlines())
    run(words, data, listing=listing)


if __name__ == "__main__":
    main()
