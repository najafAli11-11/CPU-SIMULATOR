# CPU Simulator

Custom 16-bit processor simulator with a two-pass assembler, instruction tracing, performance metrics, and graphs.

## Requirements

- Python 3
- Matplotlib (only for graph generation)

```bash
python -m pip install matplotlib
```

## Run from the project root

The simulator assembles the selected `.asm` file, prints the machine-code listing, runs the machine code, prints a step-by-step trace, and prints final metrics and changed memory values.

```bash
python -B src/simulator.py programs/program1.asm
python -B src/simulator.py programs/program2.asm
python -B src/simulator.py programs/program3.asm
python -B src/simulator.py programs/program2_opt.asm
python -B src/simulator.py programs/and_demo.asm
```

Expected final memory values:

| Program | Expected result |
|---|---|
| `program1.asm` | `memory[200]=205`, `memory[201]=41` |
| `program2.asm` | `memory[250]=36` |
| `program3.asm` | `memory[251]=7` |
| `program2_opt.asm` | `memory[250]=36` |
| `and_demo.asm` | `memory[200]=15` |

On Windows, if `python` does not have Matplotlib installed, use Python 3.13 directly:

```powershell
py -3.13 -m pip install matplotlib
py -3.13 -B src/visualize.py
```

## Generate graphs

```bash
python -B src/visualize.py
```

Optional: display the figures after saving them.

```bash
python -B src/visualize.py --show
```

Generated PNGs are written to `output/`:

- `cycles_programs.png`
- `cycles_original_vs_optimized.png`
- `mix_program1.png`
- `mix_program2.png`
- `mix_program3.png`
- `cycles_vs_memory_cost.png`

## EMU8086 files

The 8086 comparison programs are in:

- `programs/emu8086/program2.asm`
- `programs/emu8086/program3.asm`

They should produce `36` and `7`, respectively.
