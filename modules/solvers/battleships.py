from ortools.sat.python import cp_model
from modules.container.battleships import Battleships as Data, BattlePart, BATTLE_CLUES
from modules.primitives.types import PAIRE

class Position:
    __row_start:int
    __col_start:int
    __size:int
    __coords:tuple[PAIRE,...]
    def __init__(self, size:int, row_start:int, col_start:int, horizontal:bool):
        self.__size = size
        self.__row_start = row_start
        self.__col_start = col_start
        if horizontal:
            self.__coords = tuple([(self.__row_start, self.__col_start+i) for i in range(self.__size)])
        else:
            self.__coords = tuple([(self.__row_start+i, self.__col_start) for i in range(self.__size)])

    @property
    def row_start(self)->int:
        return self.__row_start

    @property
    def col_start(self)->int:
        return self.__col_start

    @property
    def size(self)->int:
        return self.__size

    @property
    def horizontal(self)->bool:
        if self.__size <= 1:
            return False
        return self.__coords[0][0] == self.__coords[1][0]

    @property
    def vertical(self)->bool:
        if self.__size <= 1:
            return False
        return self.__coords[0][1] == self.__coords[1][1]


    def coords(self)->tuple[PAIRE,...]:
        return self.__coords

    def conflict(self, p2:"Position") -> bool:
        """
        renvoie True si self et p2 sont incompatibles
        """
        if self.coords() == p2.coords():
            return True
        for r1, c1 in self.coords():
            for r2, c2 in p2.coords():
                if max(abs(r1-r2), abs(c1-c2)) <= 1:
                    return True
        return False

    def in_row(self, row:int) -> int:
        """
        renvoie le nombre de cellules que ce placement allume dans la ligne indiquée
        """
        return len([r for r,c in self.__coords if r == row])

    def in_col(self, col:int) -> int:
        """
        renvoie le nombre de cellules que ce placement allume dans la colonne indiquée
        """
        return len([r for r,c in self.__coords if c == col])

    def has(self, row:int, col:int) -> bool:
        """
        renvoie True si (row,col) est couvert par ce placement
        """
        return (row,col) in self.__coords

    def part(self, row:int, col:int) -> BattlePart:
        if (row,col) not in self.__coords:
            raise ValueError(f"({row},{col}) n'est pas dans {self.__coords}")
        if self.size == 1:
            return BattlePart.SINGLE
        index = self.__coords.index((row,col))
        if index == 0:
            if self.horizontal:
                return BattlePart.RIGHT
            else:
                return BattlePart.DOWN
        if index == self.size-1:
            if self.horizontal:
                return BattlePart.LEFT
            else:
                return BattlePart.UP
        return BattlePart.MIDDLE

    def compatible(self, row:int, col:int, known:BattlePart) -> bool:
        """
        renvoie True si cette position est compatible avec le placement connu
        on se contente de vérifier que si la position recouvre une clue,
        elle soit orientée correctement
        """
        if not self.has(row,col):
            return True
        return self.part(row, col) == known

    def all_compatibles(self, knowns:BATTLE_CLUES) -> bool:
        for (row,col),known in knowns.items():
            if not self.compatible(row,col,known):
                return False
        return True

    def __str__(self) -> str:
        if self.size == 1:
            return f"Single ({self.__row_start},{self.__col_start})"
        if self.horizontal:
            return f"H{self.size} ({self.__row_start},{self.__col_start})"
        return f"V{self.size} ({self.__row_start},{self.__col_start})"

class Solver:
    data: Data

    def __init__(self, data:Data):
        self.data = data

    def __gen_positions(self, max_size:int) -> list[Position]:
        """
        génére une liste de toutes les positions possibles. 
        """
        out = []
        for L in range(1, max_size+1):
            # hozizontaux
            for row in range(self.data.height):
                for col in range(self.data.width-L+1):
                    out.append(Position(L,row,col,True))
            # verticaux
            if L == 1:
                continue
            for col in range(self.data.width):
                for row in range(self.data.height-L+1):
                    out.append(Position(L,row,col,False))
        return out

    def solve(self) -> dict[PAIRE,BattlePart]|bool:
        model = cp_model.CpModel()

        max_size = max(self.data.ships)
        brut_positions = self.__gen_positions(max_size)

        # sélection des candidats compatibles
        positions = [p for p in brut_positions if p.all_compatibles(self.data.knowns)]

        # création d'une variable par position
        x:list[cp_model.BoolVarT] = [
            model.new_bool_var(f"placement[{i}]")
            for i,_ in enumerate(positions)
        ]

        # contraintes sur les nombres de bateaux
        for s in range(1, max_size+1):
            model.add(
                sum(x[i] for i,p in enumerate(positions) if p.size == s) == self.data.ships.count(s)
            )
        # contraintes d'occupation des colonnes
        for col, clue in enumerate(self.data.top):
            if clue<0:
                continue
            model.add(
                sum(x[i]*p.in_col(col) for i,p in enumerate(positions)) == clue
            )
        # contraintes d'occupation des lignes
        for row, clue in enumerate(self.data.right):
            if clue<0:
                continue
            model.add(
                sum(x[i]*p.in_row(row) for i,p in enumerate(positions)) == clue
            )
        # contraintes de compatibilités entre les positions
        for i, pi in enumerate(positions):
            for j,pj in enumerate(positions):
                if i>= j:
                    continue
                if pi.conflict(pj):
                    model.add(x[i]+x[j]<=1)
                    
        # chaque fragment donné doit être couvert par 1 bateau
        for (row, col), k in self.data.knowns.items():
            indices = [
                i for i, p in enumerate(positions)
                if p.has(row,col)
            ]
            if k == BattlePart.WATER:
                model.add(sum(x[i] for i in indices) == 0)
            else:
                model.add(sum(x[i] for i in indices) == 1)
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
        good_positions = [
            p for i,p in enumerate(positions)
            if bool(solver.Value(x[i]))
        ]
        out:dict[PAIRE,BattlePart] = {}
        for p in good_positions:
            for row,col in p.coords():
                out[row,col] = p.part(row,col)
        return out
