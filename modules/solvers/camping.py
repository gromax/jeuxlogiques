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
        return [
            (i+di, j+dj)
            for di,dj in deltas
            if 0 <= i+di < self.__data.height and 0 <= j+dj < self.__data.width
        ]

    def __lexico_neighbors(self, i:int, j:int) -> list[PAIRE]:
        """
        voisins dans l'ordre de lecture
        """
        deltas = [                 ( 0,1),
                  ( 1,-1), ( 1,0), ( 1,1)]
        return [
            (i+di, j+dj)
            for di,dj in deltas
            if 0 <= i+di < self.__data.height and 0 <= j+dj < self.__data.width
        ]

    def __side_neighbors(self, i:int, j:int) -> list[PAIRE]:
        deltas = [(-1,0), (0,1), (1,0), (0,-1)]
        return [
            (i+di, j+dj)
            for di,dj in deltas
            if 0 <= i+di < self.__data.height and 0 <= j+dj < self.__data.width
        ]

    def __side_neighbors_indexes(self, iline:int, icol:int) -> list[int]:
        return [i*self.__data.width+j for i,j in self.__side_neighbors(iline,icol)]

    def solve(self) -> tuple[list[bool],list[int]]|bool:
        """
        Cherche la grille solution.
        Renvoie une paire constituée de :
          Une liste de booléesn donnant la position des tentes
          Une liste de directions indiquant pour chaque arbre, la direction de la tente associée
        """
        model = cp_model.CpModel()
        width = self.__data.width
        height = self.__data.height
        trees = self.__data.trees
        N = width*height

        # -------------------------
        # Variables cellules
        # -------------------------
        tents:dict[PAIRE,cp_model.BoolVarT] = {}
        for index in range(N):
            iline = index//width
            icol = index%width
            tents[iline,icol] = model.new_bool_var(f"tents[{iline},{icol}]")
            if index in trees:
                model.add(tents[iline,icol]==False) # pas de tente sur un arbre
                continue
            side_cells_indexes = self.__side_neighbors_indexes(iline,icol)
            number_of_trees = sum(1 if index in trees else 0 for index in side_cells_indexes)
            if number_of_trees == 0:
                model.add(tents[iline, icol] == False) # tente doit avoir au moins 1 arbre voisin

        # contrainte de colonne
        for icol in range(width):
            clue = self.__data.top[icol]
            if  clue < 0:
                continue
            column = [tents[iline,icol] for iline in range(height)]
            model.add(sum(column) == clue)

        # contrainte de ligne
        for iline in range(height):
            clue = self.__data.right[iline]
            if  clue < 0:
                continue
            line = [tents[iline,icol] for icol in range(width)]
            model.add(sum(line) == clue)

        for iline,icol in tents:
            for niline, nicol in self.__lexico_neighbors(iline,icol):
                model.add(tents[iline,icol] + tents[niline,nicol] <= 1)

        # -------------------------
        # tout arbre doit avoir au moins une tente voisine
        # -------------------------
        for index in trees:
            iline = index // width
            icol = index % width
            neighbors_tents = [tents[niline,nicol] for niline,nicol in self.__side_neighbors(iline,icol)]
            model.add(sum(neighbors_tents) >= 1)

        # ---------------------------------------
        # chaque arbre doit posséder une tente
        # ---------------------------------------
        bas:list[cp_model.BoolVarT] = [
            model.new_bool_var(f"bas[{index}]") for index in trees
        ] # indique que l'arbre concerné regarde vers le bas

        haut:list[cp_model.BoolVarT] = [
            model.new_bool_var(f"haut[{index}]") for index in trees
        ] # indique que l'arbre concerné regarde vers le haut

        gauche:list[cp_model.BoolVarT] = [
            model.new_bool_var(f"gauche[{index}]") for index in trees
        ] # indique que l'arbre concerné regarde vers la gauche

        droite:list[cp_model.BoolVarT] = [
            model.new_bool_var(f"droite[{index}]") for index in trees
        ] # indique que l'arbre concerné regarde vers la droite
        mytent:list[cp_model.IntVar] = [
            model.new_int_var(0,N-1,f"mytent[{index}]") for index in trees
        ] # indice de la tente liée
        model.add_all_different(mytent) # chaque arbre a une tente différente
        for rank, index in enumerate(trees):
            model.add(bas[rank]+haut[rank]+gauche[rank]+droite[rank]==1) # pointe dans une direction
            iline = index // width
            icol = index % width
            if iline == 0:
                model.add(haut[rank] == False)
            else:
                index_top = (iline-1)*width + icol
                model.add(mytent[rank]==index_top).only_enforce_if(haut[rank])
                model.add(mytent[rank]!=index_top).only_enforce_if(haut[rank].Not())
                model.add(mytent[rank]!=index_top).only_enforce_if(tents[iline-1,icol].Not())
            if iline == height-1:
                model.add(bas[rank] == False)
            else:
                index_bottom = (iline+1)*width + icol
                model.add(mytent[rank]==index_bottom).only_enforce_if(bas[rank])
                model.add(mytent[rank]!=index_bottom).only_enforce_if(bas[rank].Not())
                model.add(mytent[rank]!=index_bottom).only_enforce_if(tents[iline+1,icol].Not())
            if icol == 0:
                model.add(gauche[rank] == False)
            else:
                index_left = index - 1
                model.add(mytent[rank]==index_left).only_enforce_if(gauche[rank])
                model.add(mytent[rank]!=index_left).only_enforce_if(gauche[rank].Not())
                model.add(mytent[rank]!=index_left).only_enforce_if(tents[iline,icol-1].Not())
            if icol == width-1:
                model.add(droite[rank] == False)
            else:
                index_right = index + 1
                model.add(mytent[rank]==index_right).only_enforce_if(droite[rank])
                model.add(mytent[rank]!=index_right).only_enforce_if(droite[rank].Not())
                model.add(mytent[rank]!=index_right).only_enforce_if(tents[iline,icol+1].Not())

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
                [bool(solver.Value(tents[index//width,index%width])) for index in range(N)],
                [solver.Value(index) for index in mytent]
            )
        return False