"""Generate the Phase 4 graphs from the simulator's machine-code runs."""

import io
import os
import sys

import matplotlib

# Save-only mode must not open windows; --show is logged in docs/decisions.md.
SHOW_WINDOWS = "--show" in sys.argv[1:]
if not SHOW_WINDOWS:
    matplotlib.use("Agg")

import matplotlib.pyplot as plt
from contextlib import redirect_stdout

# Allow `python src/visualize.py` to import the simulator from the project root.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from src import simulator as sim

OUTPUT_DIR = os.path.join(ROOT, "output")

PROGRAMS = {
    "Program 1": "programs/program1.asm",
    "Program 2": "programs/program2.asm",
    "Program 3": "programs/program3.asm",
    "Program 2 optimized": "programs/program2_opt.asm",
}


def read_machine_code(relative_path):
    """Assemble one source file once and return its words and DATA values."""
    with open(os.path.join(ROOT, relative_path), encoding="utf-8") as source:
        words, data, _ = sim.assemble(source.readlines())
    return words, data


def run_program(words, data, m=3, quiet=False):
    """Run loaded machine code and return the counter snapshot from that run."""
    if quiet:
        # The M sweep would otherwise print hundreds of trace lines; its
        # cycles are reported in the results table and in the graph.
        with redirect_stdout(io.StringIO()):
            sim.run(words, data, m)
    else:
        sim.run(words, data, m)
    return sim.metrics_snapshot()


def mix_text(mix):
    """Format the instruction mix in execution order for the table."""
    return ", ".join(f"{name} {count}" for name, count in mix.items())


def print_metrics_table(results):
    """Print every M = 3 counter value in one compact table."""
    print("\n=== METRICS TABLE (M = 3) ===")
    print(f"{'Program':<20} {'Instr':>5} {'Cycles':>6} {'CPI':>7} "
          f"{'Mem acc':>8}  Mix")
    for name, result in results.items():
        print(
            f"{name:<20} {result['instructions']:>5} {result['cycles']:>6} "
            f"{result['cpi']:>7.3f} {result['memory_accesses']:>8}  "
            f"{mix_text(result['mix'])}"
        )


def print_sweep_table(sweep, results):
    """Print cycles for M = 1..5 and the slope of each straight line."""
    print("\n=== CYCLES BY MEMORY COST ===")
    header = "Program".ljust(12) + " ".join(f"M={m}".rjust(5) for m in range(1, 6))
    print(header + "  Slope")
    for name, by_m in sweep.items():
        values = [by_m[m] for m in range(1, 6)]
        slopes = [values[i + 1] - values[i] for i in range(4)]
        slope = str(slopes[0]) if len(set(slopes)) == 1 else "not linear"
        cells = " ".join(str(value).rjust(5) for value in values)
        print(f"{name:<12} {cells}  {slope}  "
              f"(memory accesses = {results[name]['memory_accesses']})")


def save_bar(names, values, title, ylabel, filename, figures):
    """Save one labelled bar chart and keep the figure for optional display."""
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(names, values, color=["#4C72B0", "#DD8452", "#55A868"][:len(values)])
    ax.set_title(title)
    ax.set_xlabel("Program")
    ax.set_ylabel(ylabel)
    for x, value in enumerate(values):
        ax.text(x, value, str(value), ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT_DIR, filename))
    figures.append(fig)


def save_pie(name, mix, figures):
    """Save one labelled instruction-mix pie chart."""
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(mix.values(), labels=mix.keys(), autopct="%1.0f%%", startangle=90)
    ax.set_title(f"Instruction Mix - {name}")
    fig.tight_layout()
    filename = f"mix_{name.lower().replace(' ', '')}.png"
    fig.savefig(os.path.join(OUTPUT_DIR, filename))
    figures.append(fig)


def save_line(sweep, figures):
    """Save the cycles-versus-memory-cost line graph, one line per program."""
    memory_costs = list(range(1, 6))
    fig, ax = plt.subplots(figsize=(7, 4.5))
    for name in ("Program 1", "Program 2", "Program 3"):
        cycles = [sweep[name][m] for m in memory_costs]
        ax.plot(memory_costs, cycles, marker="o", label=name)
    ax.set_title("Total Cycles vs Memory Cost")
    ax.set_xlabel("Memory cost M (cycles per memory access)")
    ax.set_ylabel("Total cycles")
    ax.set_xticks(memory_costs)
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUTPUT_DIR, "cycles_vs_memory_cost.png"))
    figures.append(fig)


def main():
    """Run all programs, print results, save the graphs, and optionally show."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    machine_code = {
        name: read_machine_code(path) for name, path in PROGRAMS.items()
    }

    results = {}
    for name, (words, data) in machine_code.items():
        results[name] = run_program(words, data, 3)
    print_metrics_table(results)

    # Only Programs 1 to 3 are needed for the memory-cost line graph.
    sweep = {}
    for name in ("Program 1", "Program 2", "Program 3"):
        words, data = machine_code[name]
        sweep[name] = {
            m: run_program(words, data, m, quiet=True)["cycles"]
            for m in range(1, 6)
        }
    print_sweep_table(sweep, results)

    figures = []
    save_bar(
        ["Program 1", "Program 2", "Program 3"],
        [results[name]["cycles"] for name in ("Program 1", "Program 2", "Program 3")],
        "Total Cycles per Program",
        "Total cycles (M = 3)",
        "cycles_programs.png",
        figures,
    )
    save_bar(
        ["Program 2", "Program 2 optimized"],
        [results["Program 2"]["cycles"], results["Program 2 optimized"]["cycles"]],
        "Original vs Optimized Program 2",
        "Total cycles (M = 3)",
        "cycles_original_vs_optimized.png",
        figures,
    )
    for name in ("Program 1", "Program 2", "Program 3"):
        save_pie(name, results[name]["mix"], figures)
    save_line(sweep, figures)

    if SHOW_WINDOWS:
        plt.show()
    else:
        for fig in figures:
            plt.close(fig)


if __name__ == "__main__":
    main()
