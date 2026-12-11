from ortools.sat.python import cp_model
from modules.container.stitches import Stitches as Data
from modules.primitives.cellgroup import CellGroup

class Solver:
    __data:Data

    def __init__(self, data:Data):
        self.__data = data

    def __neighbors_from_coord(self, iline:int, icol:int) -> list[tuple[int,int]]:
        """
        itérateur
        """
        DELTAS = [(1,0),(-1,0),(0,1),(0,-1)]
        return [
            (iline+dline, icol+dcol)
            for (dline,dcol) in DELTAS
            if 0 <= iline + dline < self.__data.height and 0 <= icol + dcol < self.__data.width
        ]

    def __get_zone_index_from_coords(self, line:int, col:int) -> int:
        """
        renvoie l'indice de la zone à laquelle appartient (line,col) sinon -1
        """
        for i, z in enumerate(self.__data.zones):
            if z.has(line, col):
                return i
        return -1

    def __get_zone_neighbors(self, z:CellGroup) -> dict[int, list[tuple[int,int]]]:
        """
        renvoie un dictionnaire de forme :
        key(indice zone) : [(i,j)...]
        où (i,j) sont des paires d'indice, toujours dans l'ordre croissant,
        l'un est dans z, l'autre dans le voisin.
        """
        out = {}
        for (iline, icol) in z.coords():
            index1 = iline*self.__data.width + icol
            for n_iline, n_icol in self.__neighbors_from_coord(iline, icol):
                n_z_index = self.__get_zone_index_from_coords(n_iline, n_icol)
                if n_z_index == -1:
                    continue
                n_z = self.__data.zones[n_z_index]
                if n_z == z:
                    continue
                index2 = n_iline*self.__data.width + n_icol
                key = min(index1,index2), max(index1,index2)
                if n_z_index not in out:
                    out[n_z_index] = []
                out[n_z_index].append(key)
        return out
    
    def solve(self) -> list[tuple[int,int]]|bool:
        W = self.__data.width
        H = self.__data.height
        N = W*H
        # on veut établir une carte de chaque zone vers ses voisines
        junctions_indexes = {i:self.__get_zone_neighbors(z) for i,z in enumerate(self.__data.zones)}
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
                # js représente les jonctions de iz1 à iz2 et on sait que la somme doit être self_data.coutures
                # on peut éviter les doublons en demandant iz2>iz1
                if iz2 < iz1:
                    continue
                model.add(sum(js) == self.__data.coutures)
        # un noeud ne devrait voir qu'une seule jonction au plus
        # et encore, seulement si elle est active
        for i in range(N):
            if i not in junctions_from_i:
                model.add(cells[i]==0)
            else:
                model.add(cells[i]==sum(junctions_from_i[i]))

        # il faut enfin respecter les clues
        for icol in range(W):
            if self.__data.top[icol] == -1:
                continue
            col = [cells[iline*W+icol] for iline in range(H)]
            model.add(sum(col)==self.__data.top[icol])
        for iline in range(H):
            if self.__data.left[iline] == -1:
                continue
            line = [cells[iline*W+icol] for icol in range(W)]
            model.add(sum(line)==self.__data.left[iline])

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.__data.full_game_id} insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [key for key in junctions if bool(solver.Value(junctions[key]))]
        return False
    