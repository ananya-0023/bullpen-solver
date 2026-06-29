from collections import defaultdict

from game import (
    BullpenGame,
    BullpenGameDifficulty,
    BullpenTileCover,
    BullpenSolutionType,
    NoSolutionType,
)


class BullpenPolicySolver:
    """Policy-based bullpen solver using recursive backtracking.

    Solves the Bullpen puzzle without any external constraint solver
    dependencies. The algorithm iterates over regions in sorted order
    and tries to place bulls in candidate cells, pruning early when
    row, column, or adjacency constraints are violated.

    Implements the BullpenSolver Protocol (solvers/types.py).
    """

    def __init__(self, g: BullpenGame) -> None:
        self.game = g

    def solve(self) -> BullpenSolutionType | NoSolutionType:
        """Return a list of (row, col) positions, or None."""
        match self.game.difficulty:
            case BullpenGameDifficulty.EASY:
                return self._solve_for(bulls_per_region=1)
            case BullpenGameDifficulty.HARD:
                raise NotImplementedError(
                    "Hard difficulty is not yet implemented."
                )
            case BullpenGameDifficulty.EXTREME:
                raise NotImplementedError(
                    "Extreme difficulty is not yet implemented."
                )
            case _:
                raise ValueError("Illegal difficulty provided")

    def _build_regions(
        self, bulls_per_region: int
    ) -> dict[int, list[tuple[int, int]]] | None:
        """Map each region color to its playable (non-rock) cells.

        Returns None immediately if any region has fewer playable cells
        than bulls_per_region, making the puzzle unsolvable.
        """
        g = self.game
        d = len(g.map)
        all_region_ids: set[int] = set()
        regions: dict[int, list[tuple[int, int]]] = defaultdict(list)

        for r in range(d):
            for c in range(d):
                sq = g.map[r][c]
                all_region_ids.add(sq.tile_color)
                if sq.tile_cover != BullpenTileCover.ROCK:
                    regions[sq.tile_color].append((r, c))

        for rid in all_region_ids:
            if len(regions[rid]) < bulls_per_region:
                return None

        return dict(regions)

    def _solve_for(
        self, bulls_per_region: int
    ) -> BullpenSolutionType | NoSolutionType:
        regions = self._build_regions(bulls_per_region)
        if regions is None:
            return None

        region_ids = sorted(regions.keys())
        d = len(self.game.map)

        placed: list[tuple[int, int]] = []
        used_rows: dict[int, int] = defaultdict(int)
        used_cols: dict[int, int] = defaultdict(int)

        def _is_adjacent(row: int, col: int) -> bool:
            for pr, pc in placed:
                if abs(pr - row) <= 1 and abs(pc - col) <= 1:
                    return True
            return False

        def _place_in_region(
            region_index: int,
            cells: list[tuple[int, int]],
            cell_start: int,
            bulls_still_needed: int,
        ) -> bool:
            if bulls_still_needed == 0:
                return _backtrack(region_index + 1)

            for ci in range(cell_start, len(cells)):
                row, col = cells[ci]

                if used_rows[row] >= bulls_per_region:
                    continue
                if used_cols[col] >= bulls_per_region:
                    continue
                if _is_adjacent(row, col):
                    continue

                placed.append((row, col))
                used_rows[row] += 1
                used_cols[col] += 1

                if _place_in_region(
                    region_index, cells, ci + 1, bulls_still_needed - 1
                ):
                    return True

                placed.pop()
                used_rows[row] -= 1
                used_cols[col] -= 1

            return False

        def _backtrack(region_index: int) -> bool:
            if region_index == len(region_ids):
                for row in range(d):
                    if used_rows[row] != bulls_per_region:
                        return False
                for col in range(d):
                    if used_cols[col] != bulls_per_region:
                        return False
                return True

            region_id = region_ids[region_index]
            cells = regions[region_id]
            return _place_in_region(region_index, cells, 0, bulls_per_region)

        if _backtrack(0):
            return placed[:]
        return None
