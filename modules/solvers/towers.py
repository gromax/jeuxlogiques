from ortools.sat.python import cp_model
from modules.container.towers import Towers as Data

class Solver:
    __data:Data # informations de jeu
    def __init__(self, data:Data):
        self.__data = data

    def solve(self) -> list[int]|bool:
        model = cp_model.CpModel()
        S = self.__data.width
        assert S == self.__data.height
        

        # -------------------------
        # cellules
        # -------------------------

        c = {}
        for i in range(S):
            for j in range(S):
                c[i,j] = model.new_int_var(1, S, f"c_{i}_{j}")

        # valeurs connues
        for (i,j) in self.__data.knowns:
            model.add(c[i,j] == self.__data.knowns[i,j])

        # valeurs différentes
        for i in range(S):
            model.add_all_different([c[i,j] for j in range(S)])
            model.add_all_different([c[j,i] for j in range(S)])

        # -------------------------
        # contraintes
        # -------------------------
        # booléens disant qu'une case est supérieure à une autre
        sup = {}
        for index in range(S**2):
            i, j = index//S, index%S
            for index2 in range(S**2):
                if index == index2:
                    continue
                i2, j2 = index2//S, index2%S
                if i2 != i and j2 != j:
                    continue
                sup[i,j,i2,j2] = model.new_bool_var(f"({i},{j})>({i2},{j2})")
                model.add(c[i,j] > c[i2,j2]).only_enforce_if(sup[i,j,i2,j2])
                model.add(c[i,j] < c[i2,j2]).only_enforce_if(sup[i,j,i2,j2].Not())

        # créer pour chaque case et dans chaque direction une variable disant si elle est la plus grande dans cette direction
        # (starti, startj,di,dj) top, bottom, left, right
        sights = [(0,j,1,0) for j in range(S)] + \
                 [(S-1,j,-1,0) for j in range(S)] + \
                 [(i,0,0,1) for i in range(S)] + \
                 [(i,S-1,0,-1) for i in range(S)]
        
        for (starti, startj, di, dj), clue in zip(sights, self.__data.clues):
            if clue <= 0:
                continue
            seens = []
            for k in range(0,S):
                i = starti + di*k
                j = startj + dj*k
                s = model.new_bool_var(f"({i},{j})_seen_from_({starti-di},{startj-dj})")
                if k == 0:
                    model.add(s == True)
                else:
                    in_front_of_ij = [sup[i,j,i-m*di,j-m*dj] for m in range(1,k+1) ]
                    in_front_of_ij_not = [sup[i,j,i-m*di,j-m*dj].Not() for m in range(1,k+1) ]
                    model.add_bool_and(in_front_of_ij).only_enforce_if(s)
                    model.add_bool_or(in_front_of_ij_not).only_enforce_if(s.Not())
                seens.append(s)
            model.add(sum(seens) == clue)

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 10

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.__data.full_game_id} insoluble !!")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [solver.Value(c[index//S,index%S]) for index in range(S**2)]
        return False