from ortools.sat.python import cp_model
from modules.container.yingyang import YingYang as Data

class Solver:
    __width:int
    __height:int
    __clues:dict[tuple[int,int],bool]

    def __init__(self, data:Data):
        self.__width = data.width
        self.__height = data.height
        self.__clues = data.clues

    def __neighbors(self, i:int, j:int):
        """
        itérateur
        """
        for di,dj in [(1,0),(-1,0),(0,1),(0,-1)]:
            ni = i+di
            nj = j+dj
            if 0 <= ni < self.__height and 0 <= nj < self.__width:
                yield ni,nj
    
    def __get_white(self) -> tuple[int,int]:
        """
        retourne une case blanche
        """
        for (i,j),v in self.__clues.items():
            if v is True:
                return i,j
        raise ValueError("aucune case blanche")


    def __get_black(self) -> tuple[int,int]:
        """
        retourne une case noire
        """
        for (i,j),v in self.__clues.items():
            if v is False:
                return i,j
        raise ValueError("aucune case noire")


    def solve(self) -> dict[tuple[int,int],bool]|bool:
        N = self.__height * self.__width
        model = cp_model.CpModel()

        # -------------------------
        # Variables cellules
        # -------------------------

        whites = {}
        for i in range(self.__height):
            for j in range(self.__width):
                whites[i,j] = model.new_bool_var(f"w_{i}_{j}")
                if (i,j) not in self.__clues:
                    continue
                model.add(whites[i,j] == self.__clues[i,j])

        #-----------------------------
        # nombre de cellules whites 
        #-----------------------------
        n_whites = model.new_int_var(1, N, f"size")
        model.add(n_whites == sum(whites.values()))

        # -------------------------
        # flux des cases whites
        # -------------------------
        # il y a toujours une case blanche qui servira de racine
        f_white = {}
        for i in range(self.__height):
            for j in range(self.__width):
                for ni,nj in self.__neighbors(i,j):
                    # flux pour white
                    f_white[i,j,ni,nj] = model.new_int_var(0, N, f"flux_white ({i},{j})->({ni},{nj})")
                    # flux seulement entre cellules blanches
                    model.add(f_white[i,j,ni,nj] <= N * whites[i,j])
                    model.add(f_white[i,j,ni,nj] <= N * whites[ni,nj])
    
        f_black = {}
        for i in range(self.__height):
            for j in range(self.__width):
                for ni,nj in self.__neighbors(i,j):
                    # flux pour black
                    f_black[i,j,ni,nj] = model.new_int_var(0, N, f"flux_black ({i},{j})->({ni},{nj})")
                    # flux seulement entre cellules noires
                    model.add(f_black[i,j,ni,nj] <= N * whites[i,j].Not())
                    model.add(f_black[i,j,ni,nj] <= N * whites[ni,nj].Not())

        # -------------------------
        # conservation du flux
        # -------------------------

        # flux white
        i_root, j_root = self.__get_white()
        for i in range(self.__height):
            for j in range(self.__width):
                incoming = []
                outgoing = []

                for ni,nj in self.__neighbors(i,j):
                    incoming.append(f_white[ni,nj,i,j])
                    outgoing.append(f_white[i,j,ni,nj])

                incoming_sum = sum(incoming)
                outgoing_sum = sum(outgoing)

                if (i,j) != (i_root, j_root):
                    # cellule normale
                    model.add(incoming_sum - outgoing_sum == whites[i,j])
                else:
                    # racine
                    model.add(incoming_sum - outgoing_sum == 1 - n_whites)

        # flux black
        i_root, j_root = self.__get_black()
        for i in range(self.__height):
            for j in range(self.__width):
                incoming = []
                outgoing = []

                for ni,nj in self.__neighbors(i,j):
                    incoming.append(f_black[ni,nj,i,j])
                    outgoing.append(f_black[i,j,ni,nj])

                incoming_sum = sum(incoming)
                outgoing_sum = sum(outgoing)

                if (i,j) != (i_root, j_root):
                    # cellule normale
                    model.add(incoming_sum - outgoing_sum == whites[i,j].Not())
                else:
                    # racine
                    model.add(incoming_sum - outgoing_sum == 1 - (N-n_whites))


        # ------------------------------------------
        # vérification des carrés 2x2 et diagonales
        # ------------------------------------------
        for i in range(self.__height - 1):
            for j in range(self.__width - 1):
                square = [
                    whites[i, j],
                    whites[i + 1, j],
                    whites[i, j + 1],
                    whites[i + 1, j + 1],
                ]
                # comme il n'y a pas de 2x2 de même couleur, on impose que la somme des cellules soit 1 ou 3
                model.add(sum(square) >= 1) 
                model.add(sum(square) <= 3)

                # si deux jetons en diagonale sont noirs par ex
                # on est certain que l'un des deux autres le sera également

                diags = [
                    [whites[i,j], whites[i+1,j+1]],
                    [whites[i+1,j], whites[i,j+1]]
                ]
                for diag in diags:
                    n_diag = model.new_int_var(0, 2, f"diag")
                    model.add(n_diag == sum(diag))
                    # si n_diag1 == 2 -> 2 blancs -> sum(square) == 3
                    # si n_diag1 == 0 -> 2 noirs -> sum(square) == 1
                    s2 = model.new_bool_var("2_whites")
                    s0 = model.new_bool_var("0_white")
                    model.add(n_diag == 2).only_enforce_if(s2)
                    model.add(n_diag != 2).only_enforce_if(s2.Not())
                    model.add(n_diag == 0).only_enforce_if(s0)
                    model.add(n_diag != 0).only_enforce_if(s0.Not())

                    model.add(sum(square) == 3).only_enforce_if(s2)
                    model.add(sum(square) == 1).only_enforce_if(s0)

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print("Insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return { (i,j):bool(solver.Value(whites[i,j])) for (i,j) in whites }
        return False