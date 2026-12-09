from ortools.sat.python import cp_model
from modules.container.kenken import Kenken as Data, CLUE
from modules.primitives.cellgroup import CellGroup

class Solver:
    __size:int # taille
    __zones:tuple[CellGroup, ...]
    __clues:tuple[CLUE,...]

    def __init__(self, data:Data):
        assert data.width == data.height
        self.__size = data.width
        self.__zones = data.__zones
        self.__clues = data.__clues

    def solve(self) -> list[int]|bool:
        model = cp_model.CpModel()

        cells:dict[tuple[int,int],cp_model.IntVar] = {}
        for iline in range(self.__size):
            for icol in range(self.__size):
                cells[iline,icol] = model.new_int_var(1, self.__size, f"cells[{iline},{icol}]")

        # valeurs différentes
        for iline in range(self.__size):
            model.add_all_different([cells[iline,icol] for icol in range(self.__size)])
        for icol in range(self.__size):
            model.add_all_different([cells[iline,icol] for iline in range(self.__size)])

        # -------------------------
        # contraintes
        # -------------------------
        for z, clue in zip(self.__zones, self.__clues):
            op, result = clue
            z_cells = [cells[iline,icol] for (iline,icol) in z.coords()]
            if op == 'a': # addition
                model.add(sum(z_cells) == result)
            elif op == 's': # soustraction
                assert len(z_cells) == 2, "contraintes de soustraction seulement pour 2 cellules"
                a, b = z_cells
                c1 = model.new_bool_var("a_eq_kpb")
                c2 = model.new_bool_var("b_eq_kpa")
                model.add(a == result + b).OnlyEnforceIf(c1)
                model.add(b == result + a).OnlyEnforceIf(c2)
                model.add_bool_or([c1, c2])
            elif op == 'm': # multiplication
                # on introduit une variable pour le produit
                prod = model.new_int_var(1,self.__size**len(z_cells), "prod")
                model.add_multiplication_equality(prod, z_cells)
                model.add(prod == result)
            elif op == 'd': # division
                assert len(z_cells) == 2, "contraintes de division seulement pour 2 cellules"
                # on introduit une variable pour le quotient
                a, b = z_cells
                c1 = model.new_bool_var("a_eq_kb")
                c2 = model.new_bool_var("b_eq_ka")
                model.add(a == result * b).OnlyEnforceIf(c1)
                model.add(b == result * a).OnlyEnforceIf(c2)
                model.add_bool_or([c1, c2])

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 10

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print("Insoluble !!")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [
                solver.Value(cells[index//self.__size, index%self.__size])
                for index in range(self.__size**2)
            ]
        return False