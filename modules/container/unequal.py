from modules.primitives.direction import Direction
from modules.primitives.types import PAIRE

CONSTRAINT = tuple[PAIRE,PAIRE]

class Data:
    """
    Contient les informations de jeu
    """
    __knowns:dict[PAIRE,int]
    __constraints:tuple[CONSTRAINT,...]
    __size:int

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
    def width(self) -> int:
        return self.__size
    
    @property
    def game_id(self) -> str:
        return f"{self.__size}:{",".join(self.__cell_tag(index) for index in range(self.__size**2))}"

    def __cell_tag(self, index:int) -> str:
        iline = index//self.__size
        icol = index%self.__size
        deltas = [(i2-i1, j2-j1) for ((i1,j1),(i2,j2)) in self.__constraints if (i1,j1) == (iline,icol)]
        dirs = [str(Direction.step_to_dir(di,dj)) for (di,dj) in deltas]
        k = self.__knowns.get((iline, icol), 0)
        return f"{k}{"".join(dirs)}"

    @property
    def size(self) -> int:
        return self.__size

    @property
    def knowns(self) -> dict[PAIRE, int]:
        return self.__knowns

    @property
    def constraints(self) -> tuple[CONSTRAINT, ...]:
        return self.__constraints

    @classmethod
    def decode(cls, game_id:str) -> "Data":
        """
        game_id: chaîne selon jeu loopy de simon tatham
        """
        constraints:list[CONSTRAINT] = []
        knowns:dict[PAIRE, int] = {}

        sizeStr, valuesStr = game_id.split('a:')
        size = int(sizeStr)
        valuesStrList = valuesStr.split(',')[:size**2]


        for i, tag in enumerate(valuesStrList):
            iline = i//size
            icol = i%size
            symbols = tag[1:]
            for s in symbols:
                d = Direction(s)
                (dline, dcol) = d.delta()
                c = ((iline,icol), (iline+dline,icol+dcol))
                constraints.append(c)
            k = int(tag[0])
            if k != 0:
                knowns[iline,icol] = k
        
        return Data(size, knowns, tuple(constraints))

