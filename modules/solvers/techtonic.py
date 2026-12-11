from ortools.sat.python import cp_model
from modules.primitives.cellgroup import CellGroup
from modules.container.techtonic import Techtonic as Data

class Solver:
    data:Data

    def __init__(self, data:Data):
        self.data = data

    def __neighbors_desc(self, i:int, j:int) -> list[tuple[int,int]]:
        """
        sélectionne les voisins mais seulement dans le sens descendant
        pour ne pas mettre des contraintes en double
        """
        deltas = [                    ( 0,1),
                    ( 1,-1), ( 1,0),  ( 1,1)
        ]
        return [(i+di, j+dj) for di,dj in deltas if 0 <= i+di < self.data.height and 0 <= j+dj < self.data.width]

    def solve(self) -> list[int]|bool:
        model = cp_model.CpModel()
        # -------------------------
        # cellules
        # -------------------------
        cells:dict[tuple[int,int],cp_model.IntVar] = {}
        for z in self.data.zones:
            L:list[cp_model.IntVar] = []
            S = z.size
            for iline,icol in z.coords():
                cells[iline, icol] = model.new_int_var(1, S, f"cells[{iline},{icol}]")
                L.append(cells[iline,icol])
            model.add_all_different(L)
        
        for (iline,icol), k in self.data.clues.items():
            model.add(cells[iline,icol] == k)

        # -------------------------
        # voisinage
        # -------------------------
        for iline in range(self.data.height):
            for icol in range(self.data.width):
                for (niline,nicol) in self.__neighbors_desc(iline,icol):
                    model.add(cells[iline,icol] != cells[niline,nicol])

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 10

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.data.full_game_id} insoluble !!")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [
                solver.Value(cells[index//self.data.width, index%self.data.width])
                for index in range(self.data.width*self.data.height)
            ]
        return False