from typing import Dict, Tuple, Union, List
from modules.container.undead import Undead as Data
from ortools.sat.python import cp_model

class Solver:
    __data:Data

    def __init__(
            self,
            data:Data
        ):
        self.__data = data

    def __in_box(self, i:int, j:int) -> bool:
        """
        renvoie True si (i,j) dans le cadre
        """
        return 0 <= i < self.__data.height and 0 <= j < self.__data.width

    def __turn(self, di:int, dj:int, sens:str) -> Tuple[int,int]:
        """
        fait tourner (di,dj) selon sens du miroir L ou R
        """
        if sens == "L":
            return dj,di
        else:
            return -dj,-di

    def __cells_segment(self, start:Tuple[int,int], dir:Tuple[int,int]) -> Tuple[List[Tuple[int,int]], Tuple[int,int]]:
        """
        partant d'une case, dans une certaine direction, suit le parcours jusqu'à la sortie en suivant les mirroirs.
        s'arrête en sortant du cadre où rencontrant un miroir
        renvoie liste cellules rencontrées et position finale
        """
        di,dj = dir
        i,j = start
        L = []
        while (i,j) not in self.__data.mirrors and self.__in_box(i,j):
            L.append((i,j))
            i += di
            j += dj
        return L, (i,j)
        
    def __cells_path(self, start:Tuple[int,int], dir:Tuple[int,int]) -> List[List[Tuple[int,int]]]:
        """
        renvoie tous les segments d'un miroir à l'autre
        """
        di,dj = dir
        i,j = start
        L = []
        MAX_COUNT = 100
        while self.__in_box(i,j):
            segment, (i,j) = self.__cells_segment((i,j),(di,dj))
            if (i,j) in self.__data.mirrors:
                sens = "L" if self.__data.mirrors[i,j] else "R"
                di,dj = self.__turn(di,dj,sens)
                i += di
                j += dj
            L.append(segment)
            MAX_COUNT -= 1
            assert MAX_COUNT > 0, "Trop de réptitions dans cells_path"
        return L

    def solve(self) -> list[str]|bool:
        model = cp_model.CpModel()
        data = self.__data
        W = self.__data.width
        H = self.__data.height

        # -------------------------
        # Variables undeads
        # -------------------------
        ghost = {}
        vampire = {}
        zombie = {}
        for i in range(H):
            for j in range(W):
                ghost[i,j] = model.new_bool_var(f"g[{i},{j}]")
                vampire[i,j] = model.new_bool_var(f"v[{i},{j}]")
                zombie[i,j] = model.new_bool_var(f"z[{i},{j}]")
                if (i,j) in self.__data.mirrors:
                    model.add(ghost[i,j] == False)
                    model.add(vampire[i,j] == False)
                    model.add(zombie[i,j] == False)
                    continue
                model.add(ghost[i,j] == False).only_enforce_if(vampire[i,j])
                model.add(ghost[i,j] == False).only_enforce_if(zombie[i,j])
                model.add(vampire[i,j] == False).only_enforce_if(ghost[i,j])
                model.add(vampire[i,j] == False).only_enforce_if(zombie[i,j])
                model.add(zombie[i,j] == False).only_enforce_if(ghost[i,j])
                model.add(zombie[i,j] == False).only_enforce_if(vampire[i,j])
                model.add_bool_or([ghost[i,j], vampire[i,j], zombie[i,j]])

        #-----------------------------
        # nombre par espèce
        #-----------------------------
        
        model.add(sum(ghost.values()) == self.__data.ghosts)
        model.add(sum(vampire.values()) == self.__data.vampires)
        model.add(sum(zombie.values()) == self.__data.zombies)

        # -------------------------
        # contraintes
        # -------------------------
        constraints = data.top + data.right + data.bottom + data.left
        starts = [(0,j) for j in range(W)] + \
                 [(i,W-1) for i in range(H)] + \
                 [(H-1,j) for j in range(W)] + \
                 [(i,0) for i in range(H)]
        dirs = [(1,0)]*W + \
               [(0,-1)]*H + \
               [(-1,0)]*W + \
               [(0,1)]*H
        for constraint, start, dir in zip(constraints, starts, dirs):
            path = self.__cells_path(start, dir)
            beforeMiror = path[0]
            afterMiror = sum(path[1:],[])
            # il faut que le nombre vampire + zombie avant
            # + ghost + zombie après donne la contrainte
            undeadsBefore = [zombie[i,j] for (i,j) in beforeMiror] + [vampire[i,j] for (i,j) in beforeMiror]
            undeadsAfter  = [zombie[i,j] for (i,j) in afterMiror] + [ghost[i,j] for (i,j) in afterMiror]
            undeadsAll = undeadsBefore + undeadsAfter
            model.add(sum(undeadsAll) == constraint)
        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.__data.full_game_id} insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            output = []
            for index in range(W*H):
                i = index // W
                j = index % W
                if solver.Value(ghost[i,j]):
                    output.append("G")
                elif solver.Value(vampire[i,j]):
                    output.append("V")
                elif solver.Value(zombie[i,j]):
                    output.append("Z")
                else:
                    output.append(" ")
            return output
        return False