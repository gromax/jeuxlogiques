from ortools.sat.python import cp_model
from modules.container.aquarium import Aquarium as Data
from modules.primitives.cellgroup import CellGroup
from modules.primitives.types import PAIRE

class Solver:
    __width:int
    __height:int
    __zones:tuple[CellGroup,...]
    __top:tuple[int,...]
    __left:tuple[int,...]


    def __init__(self, data:Data):
        self.__width = data.width
        self.__height = data.height
        self.__zones = data.zones
        clues = data.clues
        self.__top = clues[:self.__width]
        self.__left = clues[self.__width:]

    def __coords_for_line(self, iline:int, z:CellGroup) -> list[PAIRE]:
        """
        renvoie la liste des paires (iline, icol) des cellules de z
        dans ligne iline
        """
        coords = z.coords()
        return [(i,j) for (i,j) in coords if i==iline]

    def solve(self) -> list[bool]|bool:
        N = self.__height * self.__width
        model = cp_model.CpModel()

        # -------------------------
        # Variables cellules
        # -------------------------
        cells:dict[PAIRE,cp_model.BoolVarT] = {
            (index//self.__width, index%self.__width): model.new_bool_var(f"cell[{index}]")
            for index in range(N)
        }

        # somme sur une ligne
        for iline in range(self.__height):
            if self.__left[iline] == -1:
                continue
            line_cells = [cells[iline,icol] for icol in range(self.__width)]
            model.add(sum(line_cells) == self.__left[iline])

        # somme sur une colonne
        for icol in range(self.__width):
            if self.__top[icol] == -1:
                continue
            col_cells = [cells[iline,icol] for iline in range(self.__height)]
            model.add(sum(col_cells) == self.__top[icol])

        # pour chaque zone, pour chaque ligne, les cellules ont même valeur
        for z in self.__zones:
            for iline in range(self.__height):
                line_cells = [cells[i,j] for (i,j) in self.__coords_for_line(iline, z)]
                if len(line_cells) <= 1:
                    continue
                for c in line_cells[1:]:
                    model.add(c == line_cells[0])

        # une cellule pleine à un niveau impose pleine en dessous
        for z in self.__zones:
            for iline in range(self.__height-1):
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
            print("Insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [bool(solver.Value(cells[index//self.__width, index%self.__width])) for index in range(N)]
        return False
    