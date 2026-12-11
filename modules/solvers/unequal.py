from modules.primitives.direction import Direction
from ortools.sat.python import cp_model
from modules.primitives.types import PAIRE
from modules.container.unequal import Unequal as Data

class Solver:
    __data:Data

    def __init__(self, data:Data):
        self.__data = data

    def solve(self) -> list[int]|bool:
        model = cp_model.CpModel()
        knowns = self.__data.knowns
        size = self.__data.width
        constraints = self.__data.constraints
        # -------------------------
        # cellules
        # -------------------------

        c = {}
        for i in range(size):
            for j in range(size):
                c[i,j] = model.new_int_var(1, size, f"c_{i}_{j}")

        # valeurs connues
        
        for i,j in knowns:
            model.add(c[i,j] == knowns[i,j])

        # valeurs différentes
        for i in range(size):
            model.add_all_different([c[i,j] for j in range(size)])
            model.add_all_different([c[j,i] for j in range(size)])

        # -------------------------
        # contraintes
        # -------------------------
        for ((i1, j1), (i2,j2)) in constraints:
            model.add(c[i1,j1] > c[i2,j2])

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 10

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.__data.full_game_id} insoluble !!")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [solver.Value(c[index//size, index%size]) for index in range(size**2)]
        return False