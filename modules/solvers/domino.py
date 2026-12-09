from ortools.sat.python import cp_model
from modules.container.domino import Domino as Data
from modules.primitives.direction import Direction

class Solver:
    __width:int
    __height:int
    __clues:tuple[int,...]


    def __init__(self, data:Data):
        self.__width = data.width
        self.__height = data.height
        self.__clues = data.clues

    def solve(self) -> tuple[list[int],list[int]]|bool:
        N = self.__height * self.__width
        W = self.__width
        H = self.__height
        model = cp_model.CpModel()

        # création des connexions
        connexions:dict[tuple[int,int,Direction],cp_model.BoolVarT] = {}
        for index in range(N):
            iline = index//W
            icol = index%W
            for d in Direction:
                connexions[iline, icol,d] = model.new_bool_var(f"connexion[{iline},{icol},{d}]")
                di, dj = d.delta()
                if not 0 <= iline+di < H or not 0 <= icol+dj < W:
                    model.add(connexions[iline,icol,d] == False)
        dominos:dict[tuple[int,int],list[cp_model.BoolVarT]] = {}
        # on assure la connexion en miroir
        for index in range(N):
            iline = index//W
            icol = index%W
            v1 = self.__clues[index]
            for d in [Direction.DOWN, Direction.RIGHT]:
                di, dj = d.delta()
                niline = iline+di
                nicol = icol+dj
                dopp = d.opposite()
                if (niline,nicol,dopp) in connexions:
                    model.add(connexions[iline,icol,d] == connexions[niline, nicol, dopp])
                    # on référence cette occurence de domino
                    v2 = self.__clues[niline*W+nicol]
                    domino = (min(v1,v2), max(v1,v2))
                    if domino not in dominos:
                        dominos[domino] = []
                    dominos[domino].append(connexions[iline,icol,d])
            # chaque noeud devrait avoir exactement une connexion
            model.add(sum(connexions[iline,icol,d] for d in Direction) == 1)
        # chaque possibilité de domino ne doit être présent qu'une fois au plus
        for connexion_group in dominos.values():
            model.add(sum(connexion_group)<=1)

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print("Insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            # on renvoie la liste des dominos pointant vers le bas
            # et la liste des dominos pointant vers la droite
            right = [
                index for index in range(N)
                if bool(solver.Value(connexions[index//W,index%W,Direction.RIGHT]))
            ]
            down = [
                index for index in range(N)
                if bool(solver.Value(connexions[index//W,index%W,Direction.DOWN]))
            ]
            return down, right
        return False
    