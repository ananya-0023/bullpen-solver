"""Benchmark: BullpenPolicySolver vs BullpenConstraintSolver.

Run with:
    python benchmark.py

Results are printed as a table using rich.
"""
import time
from pathlib import Path

from rich import print as rprint
from rich.table import Table

from game import BullpenGame
from solvers.constraint_solver import BullpenConstraintSolver
from solvers.policy_solver import BullpenPolicySolver


def _time_solver(solver_cls: type, game: BullpenGame, runs: int = 5) -> float:
    """Return mean wall-clock time in seconds over `runs` repetitions."""
    times: list[float] = []
    for _ in range(runs):
        solver = solver_cls(game)
        t0 = time.perf_counter()
        solver.solve()
        times.append(time.perf_counter() - t0)
    return sum(times) / len(times)


def run_benchmarks(example_dir: str = "./examples", runs: int = 5) -> None:
    example_files = sorted(Path(example_dir).glob("*.txt"))
    if not example_files:
        rprint("[red]No example files found in", example_dir)
        return

    table = Table(title="Solver Benchmark (mean over runs)")
    table.add_column("File", style="cyan")
    table.add_column("Difficulty", style="magenta")
    table.add_column("Policy (s)", justify="right", style="green")
    table.add_column("z3 Constraint (s)", justify="right", style="yellow")
    table.add_column("Speedup", justify="right", style="bold white")

    for fp in example_files:
        game = BullpenGame.from_filepath(fp)

        policy_time = _time_solver(BullpenPolicySolver, game, runs)

        try:
            z3_time = _time_solver(BullpenConstraintSolver, game, runs)
            speedup = f"{z3_time / policy_time:.2f}x"
        except Exception as exc:
            z3_time = float("nan")
            speedup = f"z3 error: {exc}"

        table.add_row(
            fp.name,
            game.difficulty.name,
            f"{policy_time:.6f}",
            f"{z3_time:.6f}",
            speedup,
        )

    rprint(table)
    rprint()
    rprint("[bold]Optimization directions for BullpenPolicySolver:[/bold]")
    rprint(
        "  1. [cyan]Forward checking[/cyan]: after placing each bull, "
        "precompute and prune invalid cells in remaining regions. "
        "This avoids exploring dead branches late in the search."
    )
    rprint(
        "  2. [cyan]MRV heuristic[/cyan] (Minimum Remaining Values): "
        "at each step pick the region with the fewest remaining valid cells "
        "rather than iterating in sorted order. Fails fast on tightly "
        "constrained regions."
    )
    rprint(
        "  3. [cyan]Bitboard row/col tracking[/cyan]: replace "
        "defaultdict counters with integer bitmasks for O(1) checks."
    )
    rprint(
        "  4. [cyan]Precomputed adjacency sets[/cyan]: build a set of "
        "blocked cells after each placement instead of scanning all placed "
        "bulls on every candidate check."
    )


if __name__ == "__main__":
    run_benchmarks()
