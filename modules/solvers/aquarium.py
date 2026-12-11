from ortools.sat.python import cp_model
from modules.container.aquarium import Aquarium as Data
from modules.primitives.cellgroup import CellGroup
from modules.primitives.types import PAIRE

class Solver:
    data: Data

    def __init__(self, data:Data):
        self.data = data

    def __coords_for_line(self, iline:int, z:CellGroup) -> list[PAIRE]:
        """
        renvoie la liste des paires (iline, icol) des cellules de z
        dans ligne iline
        """
        coords = z.coords()
        return [(i,j) for (i,j) in coords if i==iline]

    def solve(self) -> list[bool]|bool:
        N = self.data.height * self.data.width
        model = cp_model.CpModel()

        # -------------------------
        # Variables cellules
        # -------------------------
        cells:dict[PAIRE,cp_model.BoolVarT] = {
            (index//self.data.width, index%self.data.width): model.new_bool_var(f"cell[{index}]")
            for index in range(N)
        }

        # somme sur une ligne
        for iline in range(self.data.height):
            if self.data.left[iline] == -1:
                continue
            line_cells = [cells[iline,icol] for icol in range(self.data.width)]
            model.add(sum(line_cells) == self.data.left[iline])

        # somme sur une colonne
        for icol in range(self.data.width):
            if self.data.top[icol] == -1:
                continue
            col_cells = [cells[iline,icol] for iline in range(self.data.height)]
            model.add(sum(col_cells) == self.data.top[icol])

        # pour chaque zone, pour chaque ligne, les cellules ont même valeur
        for z in self.data.zones:
            for iline in range(self.data.height):
                line_cells = [cells[i,j] for (i,j) in self.__coords_for_line(iline, z)]
                if len(line_cells) <= 1:
                    continue
                for c in line_cells[1:]:
                    model.add(c == line_cells[0])

        # une cellule pleine à un niveau impose pleine en dessous
        for z in self.data.zones:
            for iline in range(self.data.height-1):
                line_cells = [cells[i,j] for (i,j) in self.__coords_for_line(iline, z)]
                if len(line_cells) ==0:
                    continue
                c_up = line_cells[0]
                line_cells_under = [cells[i,j] for (i,j) in self.__coords_for_line(iline+1, z)]
                if len(line_cells_under)==0:
                    continue
                c_down = line_cells_under[0]
                # c_up => c_down
                model.add(c_down == 1).only_enforce_if(c_up)

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.data.full_game_id} insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [bool(solver.Value(cells[index//self.data.width, index%self.data.width])) for index in range(N)]
        return False
    