from ortools.sat.python import cp_model
from modules.container.stitches import Stitches as Data
from modules.primitives.cellgroup import CellGroup

class Solver:
    __width:int
    __height:int
    __zones:list[CellGroup]
    __top:tuple[int,...]
    __left:tuple[int,...]


    def __init__(self, data:Data):
        self.__width = data.width
        self.__height = data.height
        self.__zones = data.zones
        clues = data.clues
        self.__top = clues[:self.__width]
        self.__left = clues[self.__width:]

    def __neighbors_from_coord(self, iline:int, icol:int) -> list[tuple[int,int]]:
        """
        itérateur
        """
        DELTAS = [(1,0),(-1,0),(0,1),(0,-1)]
        return [
            (iline+dline, icol+dcol)
            for (dline,dcol) in DELTAS
            if 0 <= iline + dline < self.__height and 0 <= icol + dcol < self.__width
        ]

    def __get_zone_index_from_coords(self, line:int, col:int) -> int:
        """
        renvoie l'indice de la zone à laquelle appartient (line,col) sinon -1
        """
        for i, z in enumerate(self.__zones):
            if z.has(line, col):
                return i
        return -1

    def __get_zone_index_from_index(self, index:int) -> int:
        """
        renvoie l'indice de la zone à laquelle appartient index sinon -1
        """
        iline = index//self.__width
        icol = index%self.__width
        return self.__get_zone_index_from_coords(iline, icol)

    def __get_zone_neighbors(self, z:CellGroup) -> dict[int, list[tuple[int,int]]]:
        """
        renvoie un dictionnaire de forme :
        key(indice zone) : [(i,j)...]
        où (i,j) sont des paires d'indice, toujours dans l'ordre croissant,
        l'un est dans z, l'autre dans le voisin.
        """
        out = {}
        for (iline, icol) in z.coords():
            index1 = iline*self.__width + icol
            for n_iline, n_icol in self.__neighbors_from_coord(iline, icol):
                n_z_index = self.__get_zone_index_from_coords(n_iline, n_icol)
                if n_z_index == -1:
                    continue
                n_z = self.__zones[n_z_index]
                if n_z == z:
                    continue
                index2 = n_iline*self.__width + n_icol
                key = min(index1,index2), max(index1,index2)
                if n_z_index not in out:
                    out[n_z_index] = []
                out[n_z_index].append(key)
        return out
    
    def solve(self) -> list[tuple[int,int]]|bool:
        N = self.__height * self.__width
        # on veut établir une carte de chaque zone vers ses voisines
        junctions_indexes = {i:self.__get_zone_neighbors(z) for i,z in enumerate(self.__zones)}
        model = cp_model.CpModel()

        # -------------------------
        # Variables cellules
        # -------------------------
        cells = [
            model.new_bool_var(f"cell {i}") for i in range(N)
        ]

        #--------------------------
        # Variables jonctions
        #-------------------------
        junctions = {}
        junctions_from_i = {}
        for iz1 in junctions_indexes:
            for iz2 in junctions_indexes[iz1]:
                js = []
                for (i,j) in junctions_indexes[iz1][iz2]:
                    if i not in junctions_from_i:
                        junctions_from_i[i] = []
                    if j not in junctions_from_i:
                        junctions_from_i[j] = []
                    if (i,j) not in junctions:
                        junction = model.new_bool_var(f"j {i}-{j}")
                        junctions[i,j] = junction
                        junctions_from_i[i].append(junction)
                        junctions_from_i[j].append(junction)
                    js.append(junctions[i,j])
                # js représente les jonctions de iz1 à iz2 et on sait que la somme doit être 1
                # on peut éviter les doublons en demandant iz2>iz1
                if iz2 < iz1:
                    continue
                model.add(sum(js) == 1)
        # un noeud ne devrait voir qu'une seule jonction au plus
        # et encore, seulement si elle est active
        for i in range(N):
            if i not in junctions_from_i:
                model.add(cells[i]==0)
            else:
                model.add(cells[i]==sum(junctions_from_i[i]))

        # il faut enfin respecter les clues
        for icol in range(self.__width):
            if self.__top[icol] == -1:
                continue
            col = [cells[iline*self.__width+icol] for iline in range(self.__height)]
            model.add(sum(col)==self.__top[icol])
        for iline in range(self.__height):
            if self.__left[iline] == -1:
                continue
            line = [cells[iline*self.__width+icol] for icol in range(self.__width)]
            model.add(sum(line)==self.__left[iline])

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print("Insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [key for key in junctions if bool(solver.Value(junctions[key]))]
        return False
    