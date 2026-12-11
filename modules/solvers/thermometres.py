from ortools.sat.python import cp_model
from modules.container.thermometres import Thermometres as Data

class Solver:
    data:Data # informations de jeu
    def __init__(self, data:Data):
        self.data = data

    def solve(self) -> list[bool]|bool:
        model = cp_model.CpModel()
        W = self.data.width
        H = self.data.height

        # -------------------------
        # cellules
        # -------------------------

        cells = {
            (index//H, index%H):model.new_bool_var(f"cells[{index//H},{index%H}]")
            for index in range(H*W)
        }

        # -------------------------
        # indices latéraux
        # -------------------------

        for iline in range(H):
            model.add(sum(cells[iline,icol] for icol in range(W)) == self.data.right[iline])
        for icol in range(W):
            model.add(sum(cells[iline,icol] for iline in range(H)) == self.data.top[icol])

        # -------------------------
        # bonne continuité des thermomètres
        # -------------------------
        for thermo in self.data.thermometres:
            for index in range(len(thermo)-1):
                iline,icol = thermo[index]
                ni,nj = thermo[index+1]
                # si c[ni,nj] => c[i,j]
                model.add(cells[iline,icol]==True).only_enforce_if(cells[ni,nj])
                # not c[i,j] => not c[ni,nj] est la contraposée.
                # inutile de l'ajouter

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 10

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.data.full_game_id} insoluble !!")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [bool(solver.Value(cells[index//W,index%W])) for index in range(H*W)]
        return False