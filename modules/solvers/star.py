from ortools.sat.python import cp_model
from modules.container.star import Star as Data
from modules.primitives.cellgroup import CellGroup

class Solver:
    __width:int
    __height:int
    __zones:list[CellGroup]
    __stars_per_zone:int

    def __init__(self, data:Data):
        self.__width = data.width
        self.__height = data.height
        self.__zones = data.zones
        self.__stars_per_zone = data.stars_per_zone

    def __neighbors_indexes(self, index) -> list[int]:
        """
        index des voisins
        """
        DELTAS = [(-1,-1), (-1, 0), (-1, 1),
                  ( 0,-1),          ( 0, 1),
                  ( 1,-1), ( 1, 0), ( 1, 1)
        ]
        iline = index//self.__width
        icol = index%self.__width
        return [
            (iline + dline)*self.__width + icol+dcol
            for (dline,dcol) in DELTAS
            if 0 <= iline + dline < self.__height and 0  <= icol + dcol < self.__width
        ]

    def solve(self) -> list[bool]|bool:
        N = self.__height * self.__width
        # on veut établir une carte de chaque zone vers ses voisines
        model = cp_model.CpModel()
        n = self.__stars_per_zone

        # -------------------------
        # Variables cellules
        # -------------------------
        cells = [
            model.new_bool_var(f"cell {i}") for i in range(N)
        ]

        # chaque colonne a n True
        for icol in range(self.__width):
            col = [cells[iline * self.__width + icol] for iline in range(self.__height)]
            model.add(sum(col)==n)
        # chaque ligne a n True
        for iline in range(self.__height):
            line = [cells[iline * self.__width + icol] for icol in range(self.__width)]
            model.add(sum(line)==n)
        # chaque zone a n True
        for z in self.__zones:
            zone = [cells[iline*self.__width+icol] for (iline,icol) in z.coords()]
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
            print("Insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [bool(solver.Value(c)) for c in cells]
        return False
    