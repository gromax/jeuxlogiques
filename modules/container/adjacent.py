from modules.primitives.direction import Direction
from modules.primitives.types import PAIRE
from modules.container.container import AbstractData

CONSTRAINT = tuple[int,int,Direction]

class Data(AbstractData):
    """
    Contient les informations de jeu
    """
    __knowns: dict[PAIRE,int]
    __constraints: tuple[CONSTRAINT, ...]
    __size: int

    def __init__(
        self,
        size:int,
        knowns:dict[PAIRE, int],
        constraints:tuple[CONSTRAINT,...]
    ):
        self.__size = size
        self.__knowns = knowns
        self.__constraints = constraints

    @property
    def height(self) -> int:
        return self.__size

    @property
    def constraints(self) -> tuple[CONSTRAINT,...]:
        return self.__constraints

    def constraints_as_dict(self) -> dict[tuple[int,int,Direction], bool]:
        out:dict[tuple[int,int,Direction], bool] = {}
        for i in range(self.__size):
            for j in range(self.__size):
                for d in [Direction.DOWN, Direction.RIGHT]:
                    out[i,j,d] = False
        for iline, icol, d in self.__constraints:
            if d == Direction.DOWN or d == Direction.RIGHT:
                out[iline, icol, d] = True
        return out

    @property
    def knowns(self) -> dict[PAIRE,int]:
        return self.__knowns
    
    @property
    def width(self) -> int:
        return self.__size
    
    @property
    def game_id(self) -> str:
        return f"{self.__size}:{",".join(self.__cell_tag(index) for index in range(self.__size**2))}"

    def __cell_tag(self, index:int) -> str:
        iline = index//self.__size
        icol = index%self.__size
        symb = ""
        if (iline,icol,Direction.RIGHT) in self.__constraints:
            symb += "R"
        if (iline,icol,Direction.DOWN) in self.__constraints:
            symb += "D"
        k = self.__knowns.get((iline, icol), 0)
        return f"{k}{symb}"
    
    @property
    def size(self) -> int:
        return self.__size

    @classmethod
    def decode(cls, game_id:str) -> "Data":
        """
        game_id: chaîne selon jeu loopy de simon tatham
        """
        knowns = {}
        sizeStr, valuesStr = game_id.split('a:')
        size = int(sizeStr)
        valuesStrList = valuesStr.split(',')[:size**2]

        constraints:list[CONSTRAINT] = []
        for i, tag in enumerate(valuesStrList):
            iline = i//size
            icol = i%size
            symbols = tag[1:]
            for d in symbols:
                dir = Direction(d)
                # j'omet les UP et LEFT
                if dir == Direction.LEFT or dir == Direction.UP:
                    continue
                constraints.append((iline,icol,Direction(d)))
            k = int(tag[0])
            if k != 0:
                knowns[iline,icol] = k
        
        return Data(size, knowns, tuple(constraints))
