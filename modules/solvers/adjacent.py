from modules.primitives.direction import Direction
from ortools.sat.python import cp_model
from modules.container.adjacent import Adjacent as Data
from modules.primitives.types import PAIRE

class Solver:
    data:Data # informations de jeu
    def __init__(self, data:Data):
        self.data = data

    def __enforce_adj_constraint(
        self,
        model:cp_model.CpModel,
        c:dict[PAIRE,cp_model.IntVar],
        i:int, j:int,
        down:bool
    ):
        tag = "down" if down else "right"
        (di, dj) = (1,0) if down else (0,1)
        b1 = model.new_bool_var(f"adj{i}_{j}_{tag}_1")
        b2 = model.new_bool_var(f"adj{i}_{j}_{tag}_2")

        model.add(c[i,j] - c[i+di,j+dj] == 1).only_enforce_if(b1)
        model.add(c[i,j] - c[i+di,j+dj] != 1).only_enforce_if(b1.Not())

        model.add(c[i,j] - c[i+di,j+dj] == -1).only_enforce_if(b2)
        model.add(c[i,j] - c[i+di,j+dj] != -1).only_enforce_if(b2.Not())

        model.add_bool_or([b1, b2])

    def __enforce_not_adj_constraint(
        self,
        model:cp_model.CpModel,
        c:dict[PAIRE,cp_model.IntVar],
        i:int,
        j:int,
        down:bool
    ):
        (di, dj) = (1,0) if down else (0,1)
        model.add(c[i,j] - c[i+di,j+dj] != 1)
        model.add(c[i,j] - c[i+di,j+dj] != -1)

    def solve(self) -> list[int]|bool:
        model = cp_model.CpModel()
        print(self)
        print(self.data)
        H = self.data.height
        W = self.data.width
        S = max(H,W) # normalement égaux
        # -------------------------
        # cellules
        # -------------------------

        c:dict[PAIRE,cp_model.IntVar] = {}
        for i in range(H):
            for j in range(W):
                c[i,j] = model.new_int_var(1, S, f"c_{i}_{j}")

        # valeurs connues
        for (i,j) in self.data.knowns:
            model.add(c[i,j] == self.data.knowns[i,j])

        # valeurs différentes
        for i in range(H):
            model.add_all_different([c[i,j] for j in range(W)])
        for j in range(W):
            model.add_all_different([c[i,j] for i in range(H)])

        # -------------------------
        # contraintes
        # -------------------------
        constraints = self.data.constraints_as_dict()
        for i in range(H-1):
            for j in range(W):
                if constraints[i,j,Direction.DOWN]:
                    self.__enforce_adj_constraint(model, c, i, j, True)
                else:
                    self.__enforce_not_adj_constraint(model, c, i, j, True)
                
        for i in range(H):
            for j in range(W-1):
                if constraints[i,j,Direction.RIGHT]:
                    self.__enforce_adj_constraint(model, c, i, j, False)
                else:
                    self.__enforce_not_adj_constraint(model, c, i, j, False)

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 10

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print("Insoluble !!")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [solver.Value(c[index//W,index%W]) for index in range(H*W)]
        return False