from game import BullpenGame
from solvers.constraint_solver import BullpenConstraintSolver
from rich import print as print

if __name__ == '__main__':
    g = BullpenGame.from_filepath('./examples/test_easy_2.txt')
    print(g.render_map())
    s = BullpenConstraintSolver(g)
    res = s.solve()
    # print(s.get_constratints())
    print(res)
    # breakpoint()
