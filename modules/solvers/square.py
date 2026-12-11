from ortools.sat.python import cp_model
from modules.container.square import Square as Data
from modules.primitives.direction import Direction
from modules.primitives.types import PAIRE

class Solver:
    data:Data # informations de jeu
    def __init__(self, data:Data):
        self.data = data

    def solve(self) -> list[tuple[int,int,int]]|bool:
        model = cp_model.CpModel()
        S = self.data.width
        knowns = self.data.knowns

        # --------------------------------------------------
        # s[i,j] taille du carré auquel appartient la cellule
        # ---------------------------------------------------
        s = {}
        for i in range(S):
            for j in range(S):
                s[i,j] = model.new_int_var(1, S, f"s[{i},{j}]")
                if (i,j) in knowns:
                    model.add(s[i,j]==knowns[i,j])

        #--------------------------------------------------
        # X[i,j] position X de la cellule dans son carré
        # Y[i,j] position Y de la cellule dans son carré 
        # -------------------------------------------------
        X = {}
        Y = {}
        for i in range(S):
            for j in range(S):
                X[i,j] = model.new_int_var(0, S-1, f"X[{i},{j}]")
                Y[i,j] = model.new_int_var(0, S-1, f"Y[{i},{j}]")
                if (i==0):
                    model.add(Y[i,j]==0)
                elif (i==S-1):
                    model.add(Y[i,j] == s[i,j]-1)
                else:
                    model.add(Y[i,j]<s[i,j])
                if (j==0):
                    model.add(X[i,j]==0)
                elif (j==S-1):
                    model.add(X[i,j]==s[i,j]-1)
                else:
                    model.add(X[i,j]<s[i,j])

        #---------------------------------
        # walls[i,j,direction]
        # donne l'état du mur i,j à droite ou en bas
        #---------------------------------
        walls = {}
        for i in range(S):
            for j in range(S):
                if j<S-1:
                    # mur droite
                    m = model.new_bool_var(f"walls[{i},{j},Droit]")
                    walls[i,j,Direction.RIGHT] = m
                    walls[i,j+1, Direction.LEFT] = m
                    model.add(X[i,j+1]==0).only_enforce_if(m)
                    model.add(X[i,j] == s[i,j]-1).only_enforce_if(m)
                    model.add(s[i,j]==s[i,j+1]).only_enforce_if(m.Not())
                    model.add(Y[i,j]==Y[i,j+1]).only_enforce_if(m.Not())
                    model.add(X[i,j]+1==X[i,j+1]).only_enforce_if(m.Not())
                if i<S-1:
                    # mur bas
                    m = model.new_bool_var(f"walls[{i},{j},bas]")
                    walls[i,j,Direction.DOWN] = m
                    walls[i+1,j, Direction.UP] = m
                    model.add(Y[i+1,j]==0).only_enforce_if(m)
                    model.add(Y[i,j] == s[i,j]-1).only_enforce_if(m)
                    model.add(s[i,j]==s[i+1,j]).only_enforce_if(m.Not())
                    model.add(Y[i,j]+1==Y[i+1,j]).only_enforce_if(m.Not())
                    model.add(X[i,j]==X[i+1,j]).only_enforce_if(m.Not())

        # à un noeud donné, il ne doit pas arriver 4 murs.
        for i in range(S-1):
            for j in range(S-1):
                node_walls = [
                    walls[i,j,Direction.RIGHT],
                    walls[i,j,Direction.DOWN],
                    walls[i+1,j,Direction.RIGHT],
                    walls[i,j+1,Direction.DOWN]
                ]
                model.add(sum(node_walls)<=3)

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 10

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.data.full_game_id} insoluble !!")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            sol = {key:solver.Value(walls[key]) for key in walls}
            return self.__format_sol(sol)
        return False

    def __format_sol(self, walls:dict[tuple[int,int,Direction],bool])->list[tuple[int,int,int]]:
        """
        reçoit un dictionnaire {(i,j):id zone}
        renvoie un liste de paire [(coin supérieur, dimensions), ...]
        """
        print(walls)
        coin = (-1,-1)
        S = self.data.width
        out:list[tuple[int,int,int]] = []
        for index in range(S**2):
            iline = index//S
            icol = index%S
            if (iline ==0 or walls[iline,icol,Direction.UP]) and (icol==0 or walls[iline,icol,Direction.LEFT]):
                # début d'un nouveau carré
                coin = (iline,icol)
            if coin != (-1,-1) and (icol==S-1 or walls[iline,icol,Direction.RIGHT]):
                # fin carré
                size = icol - coin[1] + 1
                out.append((coin[0], coin[1], size))
                coin = (-1,-1)
        return out