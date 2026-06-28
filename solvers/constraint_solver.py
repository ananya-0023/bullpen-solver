

import z3
from collections import defaultdict
from game import BullpenGame, BullpenGameDifficulty, BullpenTileCover, BullpenSolutionType, NoSolutionType

class BullpenConstraintSolver():
    class _BullpenSolverEngine():
        def __init__(self, g: BullpenGame, bulls_per_region: int):
            self._ctx = z3.Context()
            self._solver = z3.Solver(ctx=self._ctx, logFile='./logs/z3.log')
            self._d = len(g.map)
            self.symbol_map = [[z3.Int(name=f'{i}-{j}', ctx=self._ctx) for j in range(self._d)] for i in range(self._d)]
            
            # rock constraint
            for a1, b1 in zip(g.map, self.symbol_map):
                for a2, b2 in zip(a1, b1):
                    if a2.tile_cover == BullpenTileCover.ROCK:
                        self._solver.add(b2 == 0)
                        
            # adjacency constratint
            def _add_adjacency_constratint(x1: int, y1: int, x2: int, y2: int):
                idx_vars = (x1, y1, x2, y2)
                if any(v < 0 for v in idx_vars):
                    return
                if any(v >= self._d for v in idx_vars):
                    return
                if x2-x1<0 or y2-y1<0:
                    return
                if x2-x1>1 or y2-y1>1:
                    return
                self._solver.add(self.symbol_map[x1][y1] + self.symbol_map[x2][y2] <= 1)
            def _create_adjacency_rules(x, y):
                deltas = (0, 1)
                for di in deltas:
                    for dj in deltas:
                        if di == 0 and dj == 0:
                            continue
                        _add_adjacency_constratint(x, y, x + di, y + dj)
            for i in range(self._d):
                for j in range(self._d):
                    _create_adjacency_rules(i, j)
            
            # row sum constraint
            for row in self.symbol_map:
                self._solver.add(z3.Sum(row) == bulls_per_region)
            
            # col sum constraint
            print(self.symbol_map)
            for col in range(self._d):
                targets = [self.symbol_map[row][col] for row in range(self._d)]
                sm = z3.Sum(targets)
                self._solver.add(sm == bulls_per_region)
                
            # tile constraint
            colors_dict = defaultdict(list)
            for a1, b1 in zip(g.map, self.symbol_map):
                for a2, b2 in zip(a1, b1):
                    colors_dict[a2.tile_color].append(b2)
            for _, vl in colors_dict.items():
                self._solver.add(z3.Sum(vl) == bulls_per_region)
                
        def solve(self) -> BullpenSolutionType | None:
            if self._solver.check() != z3.sat:
                return None # todo: mb make into an exception or smthng
            model = self._solver.model()
            o = []
            for i in range(self._d):
                for j in range(self._d):
                    if model[self.symbol_map[i][j]] == 1:
                        o.append((i, j))
            return o
        def get_constraints(self) -> z3.AstVector:
            return self._solver.assertions()
            
            
    def __init__(self, g: BullpenGame):
        self.game = g
    
    # def _model(self):
    #     self.
        
    def solve(self) -> BullpenSolutionType | NoSolutionType:
        match self.game.difficulty:
            case BullpenGameDifficulty.EASY:
                self.engine = self._BullpenSolverEngine(self.game, bulls_per_region=1)
            case BullpenGameDifficulty.HARD:
                self.engine = self._BullpenSolverEngine(self.game, bulls_per_region=2)
            case BullpenGameDifficulty.EXTREME:
                self.engine = self._BullpenSolverEngine(self.game, bulls_per_region=3)
            case _:
                raise ValueError("Illegal difficulty provided")
        return self.engine.solve()
            
    def get_constratints(self):
        return self.engine.get_constraints()
        
        