from ortools.sat.python import cp_model
from modules.container.nurikabe import Data
from modules.primitives.types import PAIRE

class Solver:
    __width:int
    __height:int
    __clues:dict[PAIRE,int]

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
    
    def solve(self) -> list[bool]|bool:
        N = self.__height * self.__width
        Islands = len(self.__clues)
        posIslands = list(self.__clues.keys())
        sizeIslands = list(self.__clues.values())

        model = cp_model.CpModel()

        # -------------------------
        # Variables cellules
        # -------------------------
        cell = {}
        river = {}
        for i in range(self.__height):
            for j in range(self.__width):
                cell[i,j] = model.new_int_var(0,Islands,f"c_{i}_{j}")
                if (i,j) in self.__clues:
                    index = posIslands.index((i,j))
                    model.add(cell[i,j] == index+1)
                river[i,j] = model.new_bool_var(f"r_{i}_{j}")
                model.add(cell[i,j]==0).only_enforce_if(river[i,j])
                model.add(cell[i,j]!=0).only_enforce_if(river[i,j].Not())

        # -------------------------
        # 2 voisins numérotés => rivière
        # -------------------------
        for key in self.__two_numbers():
            model.add(river[key] == True)

        #-----------------------------
        # nombre de cellules rivière 
        #-----------------------------
        n_river = model.new_int_var(1, N, f"river size")
        model.add(n_river == sum(river.values()))

        # -------------------------
        # flux des cases rivière
        # -------------------------
        # on ne connaît pas la case racine il faut donc des variables pour cela
        root = {}
        for i in range(self.__height):
            for j in range(self.__width):
                root[i,j] = model.new_bool_var(f"river root is ({i},{j})")
                # case numérotée pas sur la rivière
                if (i,j) in self.__clues:
                    model.add(root[i,j] == False)

        # Une seule racine
        model.add(sum(root.values()) == 1)

        # La cellule root doit être active
        for i in range(self.__height):
            for j in range(self.__width):
                model.add(root[i,j] <= river[i,j])

        # flux river
        f_river = {}
        for i in range(self.__height):
            for j in range(self.__width):
                for ni,nj in self.__neighbors(i,j):
                    # flux pour river
                    f_river[i,j,ni,nj] = model.new_int_var(0, N, f"f_river_{i}_{j}_{ni}_{nj}")
                    # flux seulement entre cellules de la rivière
                    model.add(f_river[i,j,ni,nj] <= N * river[i,j])
                    model.add(f_river[i,j,ni,nj] <= N * river[ni,nj])

        # -------------------------
        # conservation du flux rivière
        # -------------------------

        for i in range(self.__height):
            for j in range(self.__width):
                incoming = []
                outgoing = []

                for ni,nj in self.__neighbors(i,j):
                    incoming.append(f_river[ni,nj,i,j])
                    outgoing.append(f_river[i,j,ni,nj])

                incoming_sum = sum(incoming)
                outgoing_sum = sum(outgoing)

                model.add(incoming_sum - outgoing_sum == 1 - n_river).only_enforce_if(root[i,j])
                model.add(incoming_sum - outgoing_sum == river[i,j]).only_enforce_if(root[i,j].Not())
        


        # -------------------------
        # pas de mare 2x2
        # -------------------------

        for i in range(self.__height - 1):
            for j in range(self.__width - 1):
                mare = [
                    river[i, j],
                    river[i + 1, j],
                    river[i, j + 1],
                    river[i + 1, j + 1],
                ]
                model.add(sum(mare) <= 3)

        #-------------------------------
        # Deux îles ne se touchent pas
        #-----------------------------
        for i in range(self.__height):
            for j in range(self.__width):
                if i<self.__height-1:
                    # doivent être égaux ou de produit nul
                    c_eq = model.new_bool_var("eq")
                    c_a0 = model.new_bool_var("a0")
                    c_b0 = model.new_bool_var("b0")

                    model.add(cell[i,j] == cell[i+1,j]).only_enforce_if(c_eq)
                    model.add(cell[i,j] == 0).only_enforce_if(c_a0)
                    model.add(cell[i+1,j] == 0).only_enforce_if(c_b0)
                    model.add_bool_or([c_eq, c_a0, c_b0])
                if j<self.__width-1:
                    # doivent être égaux ou de produit nul
                    c_eq = model.new_bool_var("eq")
                    c_a0 = model.new_bool_var("a0")
                    c_b0 = model.new_bool_var("b0")

                    model.add(cell[i,j] == cell[i,j+1]).only_enforce_if(c_eq)
                    model.add(cell[i,j] == 0).only_enforce_if(c_a0)
                    model.add(cell[i,j+1] == 0).only_enforce_if(c_b0)
                    model.add_bool_or([c_eq, c_a0, c_b0])

        #-------------------------------
        # flux pour les îles
        #-------------------------------
        is_on_island = {}
        f_island = {}
        for island_i in range(Islands):
            S = sizeIslands[island_i]
            i_root, j_root = posIslands[island_i]
            # -------------------------
            # Appartenance aux îles
            # -------------------------
            for i in range(self.__height):
                for j in range(self.__width):
                    is_on_island[island_i, i, j] = model.new_bool_var(f"ison_{island_i}_{i}_{j}")
                    if (i,j) == (i_root, j_root):
                        model.add(is_on_island[island_i, i, j] == True)
                    elif (i,j) in self.__clues or self.__dist(i_root,j_root,i,j)>=S:
                        model.add(is_on_island[island_i, i, j] == False)
                    model.add(cell[i,j] == island_i+1).only_enforce_if(is_on_island[island_i, i, j])
                    model.add(cell[i,j] != island_i+1).only_enforce_if(is_on_island[island_i, i, j].Not())
                    
            # -------------------------
            # Création des flux
            # -------------------------
            for i in range(self.__height):
                for j in range(self.__width):
                    for ni,nj in self.__neighbors(i,j):
                        # flux pour l'île
                        f_island[island_i,i,j,ni,nj] = model.new_int_var(0, S, f"f_island_{island_i}_{i}_{j}_{ni}_{nj}")
                        # flux seulement entre cellules d'une même île
                        model.add(f_island[island_i,i,j,ni,nj] <= S * is_on_island[island_i,i,j])
                        model.add(f_island[island_i,i,j,ni,nj] <= S * is_on_island[island_i,ni,nj])
            
            # -------------------------
            # conservation du flux
            # -------------------------
            for i in range(self.__height):
                for j in range(self.__width):
                    incoming = []
                    outgoing = []

                    for ni,nj in self.__neighbors(i,j):
                        incoming.append(f_island[island_i,ni,nj,i,j])
                        outgoing.append(f_island[island_i,i,j,ni,nj])

                    incoming_sum = sum(incoming)
                    outgoing_sum = sum(outgoing)

                    if (i,j) != (i_root, j_root):
                        # cellule normale
                        model.add(incoming_sum - outgoing_sum == is_on_island[island_i,i,j])
                    else:
                        # racine
                        model.add(incoming_sum - outgoing_sum == 1 - S)

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print("Insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [solver.Value(river[index//self.__width,index%self.__width]) for index in range(N)]
        return False
    
    def __two_numbers(self) -> list[PAIRE]:
        """
        retourne la liste des cases ayant 2 voisins numérotés
        """
        output = []
        for i in range(self.__height):
            for j in range(self.__width):
                if (i,j) in self.__clues:
                    continue
                count = 0
                for ni,nj in self.__neighbors(i,j):
                    if (ni,nj) in self.__clues:
                        count += 1
                if count == 2:
                    output.append((i,j))
        return output
    
    def __dist(self, i:int, j:int, ni:int, nj:int) -> int:
        """
        renvoie une distance 1 entre (i,j) et (ni,nj)
        """
        return abs(i-ni) + abs(j-nj)