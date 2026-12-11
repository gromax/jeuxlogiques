from modules.container.camping import Camping as Data
from modules.primitives.direction import Direction
from modules.primitives.types import PAIRE
from ortools.sat.python import cp_model

class Solver:
    __data:Data

    def __init__(self, data:Data):
        self.__data = data

    def __neighbors(self, i:int, j:int) -> list[PAIRE]:
        deltas = [(-1,-1), (-1,0), (-1,1),
                  ( 0,-1),         ( 0,1),
                  ( 1,-1), ( 1,0), ( 1,1)]
        return [(i+di, j+dj) for di,dj in deltas]

    def __side_neighbors(self, i:int, j:int) -> list[PAIRE]:
        deltas = [(-1,0), (0,1), (1,0), (0,-1)]
        return [(i+di, j+dj) for di,dj in deltas]

    def solve(self) -> tuple[list[bool],list[int]]|bool:
        """
        Cherche la grille solution.
        Renvoie une paire constituée de :
          Une liste de booléesn donnant la position des tentes
          Une liste de directions indiquant pour chaque arbre, la direction de la tente associée
        """
        LDir = list(Direction)
        model = cp_model.CpModel()
        width = self.__data.width
        height = self.__data.height

        # -------------------------
        # Variables cellules
        # -------------------------
        c = {}

        for i in range(height):
            line = []
            for j in range(width):
                c[i,j] = model.new_bool_var(f"c_{i}_{j}")
                line.append(c[i,j])
                if i*width + j in self.__data.trees:
                    model.add(c[i,j]==False) # pas de tente sur un arbre
                ns = self.__side_neighbors(i,j)
                ntrees = len([(ni,nj) for (ni,nj) in ns if ni*width + nj in self.__data.trees])
                if ntrees == 0:
                    model.add(c[i,j]==False) # pas de tente si pas d'arbre voisin
            model.add(sum(line) == self.__data.right[i]) # nombre par ligne

        for j in range(width):
            col = []
            for i in range(height):
                col.append(c[i,j])
            model.add(sum(col) == self.__data.top[j]) # nombre par colonne

        # j'ajoute des cases ext pour les effets de bord
        c_ext = model.new_bool_var(f"c_ext")
        model.add(c_ext == False)
        for i in range(height):
            c[i,-1] =  c_ext
            c[i,width] =  c_ext
        for j in range(-1,width+1):
            c[-1,j] = c_ext
            c[height,j] = c_ext

        # -------------------------
        # deux tentes ne se touchent pas
        # -------------------------
        for i in range(height):
            for j in range(width):
                for (ni,nj) in self.__neighbors(i,j):
                    model.add(c[i,j] + c[ni,nj] <= 1)

        # -------------------------
        # tout arbre doit avoir au moins une tente voisine
        # -------------------------
        for index in self.__data.trees:
            i = index // width
            j = index % width
            model.add(sum([c[ni,nj] for ni,nj in self.__side_neighbors(i,j)]) >= 1)

        # ---------------------------------------
        # chaque arbre doit posséder une tente
        # ---------------------------------------
        # on donnera un indice 1-4 pour h,d,b,g
        indexesForTrees = []
        deltas = [d.delta() for d in LDir]
        for rank, index in enumerate(self.__data.trees):
            i = index // width
            j = index % width
            v = model.new_int_var(0, len(LDir)-1, f"tent_for_tree_{rank}")
            candidates = [c[i+di, j+dj] for (di,dj) in deltas]
            model.add_element(v, candidates, 1)
            indexTent = model.new_int_var(0, height*width-1 , f"indexTent_for_tree_{rank}")
            indexesForTrees.append(indexTent)
            dirs = [model.new_bool_var(d.label) for d in LDir]
            model.add(sum(dirs) == 1)
            for k, d in enumerate(dirs):
                model.add(v == k).OnlyEnforceIf(d)
                di, dj = LDir[k].delta()
                model.add(indexTent == (i+di)*width + j+dj).OnlyEnforceIf(d)
        model.add_all_different(indexesForTrees)

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.__data.full_game_id} insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return (
                [bool(solver.Value(c[index//width,index%width])) for index in range(width*height)],
                [solver.Value(index) for index in indexesForTrees]
            )
        return False