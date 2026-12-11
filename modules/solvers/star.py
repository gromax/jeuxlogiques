from ortools.sat.python import cp_model
from modules.container.star import Star as Data
from modules.primitives.cellgroup import CellGroup

class Solver:
    data:Data

    def __init__(self, data:Data):
        self.data = data

    def __neighbors_indexes(self, index) -> list[int]:
        """
        index des voisins
        """
        DELTAS = [(-1,-1), (-1, 0), (-1, 1),
                  ( 0,-1),          ( 0, 1),
                  ( 1,-1), ( 1, 0), ( 1, 1)
        ]
        iline = index//self.data.width
        icol = index%self.data.width
        return [
            (iline + dline)*self.data.width + icol+dcol
            for (dline,dcol) in DELTAS
            if 0 <= iline + dline < self.data.height and 0  <= icol + dcol < self.data.width
        ]

    def solve(self) -> list[bool]|bool:
        N = self.data.height * self.data.width
        # on veut établir une carte de chaque zone vers ses voisines
        model = cp_model.CpModel()
        n = self.data.stars_per_zone

        # -------------------------
        # Variables cellules
        # -------------------------
        cells = [
            model.new_bool_var(f"cell {i}") for i in range(N)
        ]

        # chaque colonne a n True
        for icol in range(self.data.width):
            col = [cells[iline * self.data.width + icol] for iline in range(self.data.height)]
            model.add(sum(col)==n)
        # chaque ligne a n True
        for iline in range(self.data.height):
            line = [cells[iline * self.data.width + icol] for icol in range(self.data.width)]
            model.add(sum(line)==n)
        # chaque zone a n True
        for z in self.data.zones:
            zone = [cells[iline*self.data.width+icol] for (iline,icol) in z.coords()]
            model.add(sum(zone)==n)

        # voisins d'une étoile doivent être vide
        for i in range(N):
            for j in self.__neighbors_indexes(i):
                model.add(cells[j] == 0).only_enforce_if(cells[i])

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.data.full_game_id} insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [bool(solver.Value(c)) for c in cells]
        return False
    