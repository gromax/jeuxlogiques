from ortools.sat.python import cp_model
from modules.container.lits import Lits as Data
from modules.primitives.types import PAIRE
from modules.primitives.cellgroup import CellGroup
from enum import Enum

TCOORDS = tuple[PAIRE,PAIRE,PAIRE,PAIRE]

class Tetromino(Enum):
    L = "L"
    I = "I"
    T = "T"
    S = "S"
    @classmethod
    def normalize_coords(cls, positions:TCOORDS|list[PAIRE])-> TCOORDS:
        """
        forme un quadruplet en plaçant le coint inférieur gauche en 0,0
        et en mettant en ordre lexicographique
        suite à cela les seuls valides sont :
        *** *     *  *   **      
        *   *** *** *** **  **** 
        """
        assert len(positions) == 4
        rmin = min(row for row,_ in positions)
        cmin = min(col for _,col in positions)
        coords = [(row - rmin, col-cmin) for (row,col) in positions]
        rmax = max(row for row,_ in coords)
        cmax = max(col for _,col in coords)
        if (0,0) not in coords and (0,cmax) in coords:
            coords = [(row, cmax-col) for (row,col) in coords]
        elif (0,0) not in coords and (rmax,0) in coords:
            coords = [(rmax-row, col) for (row,col) in coords]
        if rmax>cmax:
            coords = [(col, row) for (row,col) in coords]
        coords = sorted(coords)
        return (coords[0], coords[1], coords[2], coords[3])

    @classmethod
    def from_pos(cls, positions:TCOORDS|list[PAIRE]) -> "Tetromino":
        """
        on cherche le tétromino correspondant à une position
        les coords sont données sous forme non normalisées
        """
        return cls.__from_posn(cls.normalize_coords(positions))

    @classmethod
    def __from_posn(cls, positions:TCOORDS) -> "Tetromino":
        """
        on cherche le tétromino correspondant à une position
        les coords sont données sous forme normalisées
        """
        if positions == ((0,0),(0,1),(1,0),(1,1)):
            raise ValueError("Tétromino O invalide.")
        if positions == ((0,0),(0,1),(0,2),(0,3)):
            return Tetromino.I
        if positions == ((0,0),(0,1),(0,2),(1,1)):
            return Tetromino.T
        if positions == ((0,0),(0,1),(1,1),(1,2)):
            return Tetromino.S
        if positions in (
            ((0,0),(0,1),(0,2),(1,2)),
            ((0,0),(1,0),(1,1),(1,2)),
            ((0,0),(0,1),(0,2),(1,0))
        ):
            return Tetromino.L
        raise ValueError(f"Tétromino invalide :{positions}")

class Position:
    __coords:tuple[PAIRE,PAIRE,PAIRE,PAIRE]
    __tetromino:Tetromino
    def __init__(self, coords:TCOORDS|list[PAIRE]):
        assert len(coords) == 4
        if isinstance(coords, list):
            self.__coords = (coords[0], coords[1], coords[2], coords[3])
        else:
            self.__coords = coords
        self.__tetromino = Tetromino.from_pos(coords)

    @property
    def tetromino(self)->Tetromino:
        return self.__tetromino

    def coords(self)->tuple[PAIRE,...]:
        return self.__coords

    def is_adjacent(self, p2:"Position") -> bool:
        """
        renvoie True si self et p2 ont un bord commun
        """
        for r1, c1 in self.coords():
            for r2, c2 in p2.coords():
                if abs(r1-r2) + abs(c1-c2) == 1:
                    return True
        return False

    def conflict(self, p2:"Position") -> bool:
        """
        renvoie True si self et p2 sont incompatibles
        """
        if self.coords() == p2.coords():
            return False
        if not self.is_adjacent(p2):
            return False
        return self.tetromino == p2.tetromino

    def has(self, row:int, col:int) -> bool:
        return (row, col) in self.__coords

class Solver:
    data: Data

    def __init__(self, data:Data):
        self.data = data

    def __neighbors(self, row:int, col:int) -> list[PAIRE]:
        W = self.data.width
        H = self.data.height
        DELTA = [(-1,0), (1,0), (0,-1), (0,1)]
        return [
            (row+dr, col+dc)
            for dr, dc in DELTA
            if 0 <= row+dr < H and 0 <= col+dc < W
        ]
        

    def __gen_zone_positions(self, coords:list[PAIRE], cumul:list[Position], rank:int):
        """
        coords: liste des coordonnées de la zone envisagées
        rank: pour la récursvité, on envisage des sous zone en supprimant une paire à partir de rank
        génére récursivement une liste de toutes les positions possibles dans une zone 
        """
        if len(coords)<4:
            return
        if len(coords) == 4:
            try:
                p = Position(coords)
                cumul.append(p)
            except:
                pass
            return
        for i in range(rank, len(coords)):
            self.__gen_zone_positions(coords[:i]+coords[i+1:], cumul, i)

    def solve(self) -> list[bool]|bool:
        model = cp_model.CpModel()
        W = self.data.width
        H = self.data.height
        all_positions:list[list[Position]] = []
        for z in self.data.zones:
            z_positions:list[Position] = []
            self.__gen_zone_positions(z.coords(), z_positions, 0)
            all_positions.append(z_positions)
        
        # création d'une variable par position
        x:list[list[cp_model.BoolVarT]] = [
            [
                model.new_bool_var(f"placement[{j},{i}]")
                for i,_ in enumerate(z_positions)
            ]
            for j,z_positions in enumerate(all_positions)
        ]

        # un tétromino par zone
        for z in x:
            model.add(sum(item for item in z)==1)
        # deux tétromino de zone voisines doivent être compatibles
        for i in range(len(x)):
            zi = x[i]
            for j in range(i+1, len(x)):
                zj = x[j]
                for ii, itemi in enumerate(zi):
                    for jj, itemj in enumerate(zj):
                        if all_positions[i][ii].conflict(all_positions[j][jj]):
                            model.add(itemi + itemj <= 1)
        # variables de cellules
        cells:dict[PAIRE, cp_model.BoolVarT] = {}
        for i,z in enumerate(self.data.zones):
            for row, col in z.coords():
                cells[row, col] = model.new_bool_var(f"cells[{row},{col}]")
                model.add(
                    cells[row,col] == sum(
                        x[i][j]
                        for j,pos in enumerate(all_positions[i])
                        if pos.has(row,col)
                    )
                )

        # pas de carré 2x2
        for row in range(H-1):
            for col in range(W-1):
                model.add(cells[row,col]+cells[row+1,col]+cells[row,col+1]+cells[row+1,col+1]<4)

        # nombre des cases LITS
        Nb = 4*len(self.data.zones)

        # flux des cases noires
        # on ne connaît pas la case racine il faut donc des variables pour cela
        root = {}
        for row in range(H):
            for col in range(W):
                root[row,col] = model.new_bool_var(f"root_is({row},{col})")
                model.add(root[row,col] <= cells[row,col]) # root doit être noire
        # Une seule racine
        model.add(sum(root.values()) == 1)

        # flux
        flux = {}
        for row in range(H):
            for col in range(W):
                for nr,nc in self.__neighbors(row,col):
                    # flux
                    flux[row,col,nr,nc] = model.new_int_var(0, Nb, f"flux({row},{col})=>({nr},{nc})")
                    # flux seulement entre cellules actives
                    model.add(flux[row,col,nr,nc] <= Nb * cells[row,col])
                    model.add(flux[row,col,nr,nc] <= Nb * cells[nr,nc])
        # conservation du flux
        for row in range(H):
            for col in range(W):
                neigbors = self.__neighbors(row, col)
                incoming = sum(flux[nr,nc,row,col] for nr, nc in neigbors)
                outgoing = sum(flux[row,col,nr,nc] for nr, nc in neigbors)
                model.add(incoming - outgoing == 1 - Nb).only_enforce_if(root[row,col])
                model.add(incoming - outgoing == cells[row,col]).only_enforce_if(root[row,col].Not())
        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.data.full_game_id} insoluble !")
        if not(status == cp_model.FEASIBLE or status == cp_model.OPTIMAL):
            return False
        return [
            bool(solver.Value(cells[index//W,index%W]))
            for index in range(H*W)
        ]
