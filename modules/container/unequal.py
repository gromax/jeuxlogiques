from modules.primitives.direction import Direction
from modules.primitives.types import PAIRE, MCLUES, DCLUES
from modules.container.container import AbstractData
from modules.primitives.direction import Direction
from types import MappingProxyType

CONSTRAINT = tuple[PAIRE,PAIRE]

class Unequal(AbstractData):
    __knowns:MCLUES
    __constraints:tuple[CONSTRAINT,...]

    def __init__(
        self,
        size:int,
        knowns:DCLUES,
        constraints:tuple[CONSTRAINT,...]|list[tuple[Direction,int,int]]
    ):
        super().__init__(size, size)
        self.__knowns = MappingProxyType(knowns.copy())
        # la contrainte donne toujours les coordonnées du plus grand, puis les coordonnées du plus petit
        if isinstance(constraints,list):
            paire_constraints = []
            for d, iline, icol in constraints:
                diline, dicol = d.delta()
                paire_constraints.append(((iline,icol),(iline+diline,icol+dicol)))
            self.__constraints = tuple(paire_constraints)
        else:
            self.__constraints = constraints
  
    @property
    def game_id(self) -> str:
        return f"{self.width}:{",".join(self.__cell_tag(index) for index in range(self.width**2))}"

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "inégal"

    def __cell_tag(self, index:int) -> str:
        iline = index//self.width
        icol = index%self.width
        deltas = [(i2-i1, j2-j1) for ((i1,j1),(i2,j2)) in self.__constraints if (i1,j1) == (iline,icol)]
        dirs = [str(Direction.step_to_dir(di,dj)) for (di,dj) in deltas]
        k = self.__knowns.get((iline, icol), 0)
        return f"{k}{"".join(dirs)}"

    @property
    def knowns(self) -> MCLUES:
        return self.__knowns

    @property
    def constraints(self) -> tuple[CONSTRAINT, ...]:
        return self.__constraints

    @classmethod
    def decode(cls, game_id:str) -> "Unequal":
        """
        game_id: chaîne selon jeu loopy de simon tatham
        """
        constraints:list[CONSTRAINT] = []
        knowns:dict[PAIRE, int] = {}

        sizeStr, valuesStr = game_id.split(':')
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
        
        return Unequal(size, knowns, tuple(constraints))

