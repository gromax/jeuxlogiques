from ortools.sat.python import cp_model
from modules.container.norinori import Norinori as Data
from modules.primitives.cellgroup import CellGroup

class Solver:
    __data: Data

    def __init__(self, data:Data):
        self.__data = data

    def __neighbors(self, index:int) -> list[int]:
        """
        itérateur
        """
        DELTAS = [(1,0),(-1,0),(0,1),(0,-1)]
        iline = index // self.__data.width
        icol = index % self.__data.width
        return [
            (iline+dline)*self.__data.width + (icol+dcol)
            for (dline,dcol) in DELTAS
            if 0 <= iline + dline < self.__data.height and 0 <= icol + dcol < self.__data.width
        ]
    
    def solve(self) -> list[bool]|bool:
        N = self.__data.height * self.__data.width
        model = cp_model.CpModel()

        # -------------------------
        # Variables cellules
        # -------------------------
        cells = [
            model.new_bool_var(f"cell {i}") for i in range(N)
        ]

        # 2 on par zone
        for z in self.__data.zones:
            zcells = [cells[iline*self.__data.width+icol] for (iline,icol) in z.coords()]
            model.add(sum(zcells) == 2)

        # une cellule on a exactement 1 voisine on
        for index, c in enumerate(cells):
            ncells = [cells[i] for i in self.__neighbors(index)]
            model.add(sum(ncells)==1).only_enforce_if(cells[index])

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.__data.full_game_id} isnsoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [bool(solver.Value(c)) for c in cells]
        return False
    