from modules.primitives.types import PAIRE, DCLUES, MCLUES
import modules.tathamdecoder.misc as tat
from modules.container.container import AbstractData
from types import MappingProxyType

class Towers(AbstractData):
    """
    Contient les informations de jeu
    """
    __knowns:MCLUES
    __clues:tuple[int, ...]
    __size:int

    def __init__(
        self,
        size:int,
        clues:tuple[int,...],
        knowns:DCLUES
    ):
        super().__init__(size, size)
        self.__size = size
        self.__knowns = MappingProxyType(knowns.copy())
        self.__clues = clues

    @property
    def height(self) -> int:
        return self.__size
    
    @property
    def width(self) -> int:
        return self.__size

    @property
    def size(self) -> int:
        return self.__size

    @property
    def game_id(self) -> str:
        # Forme :
        # size:[borders séparés de /][,cases connues]
        # ex: 5:///4//3//2//3/4/////////2,2k2l
        str_clues = tat.code_list_int(
            self.__clues,
            delta = False
        )
        if len(self.__knowns) == 0:
            return f"{self.__size}:{'/'.join(str_clues)}"
        code_knowns = tat.code_grid_clues(
            self.width,
            self.height,
            self.knowns,
        )
        return f"{self.__size}:{'/'.join(str_clues)},{code_knowns}"

    @property
    def top(self) -> tuple[int, ...]:
        return self.__clues[:self.__size]
    
    @property
    def bottom(self) -> tuple[int, ...]:
        return self.__clues[self.__size:2*self.__size]

    @property
    def left(self) -> tuple[int, ...]:
        return self.__clues[2*self.__size:3*self.__size]

    @property
    def right(self) -> tuple[int, ...]:
        return self.__clues[3*self.__size:]

    @property
    def knowns(self) -> MCLUES:
        return self.__knowns
    
    @property
    def clues(self) -> tuple[int, ...]:
        return self.__clues

    @classmethod
    def decode(cls, game_id:str) -> "Towers":
        # ex: 5:///4//3//2//3/4/////////2,2k2l
        sizeStr, content = game_id.split(':')
        size = int(sizeStr)
        if ',' in content:
            cluesStr, knownsStr = content.split(',')
        else:
            cluesStr = content
            knownsStr = ""
        if "/" in cluesStr:
            clues = [-1 if item =="" else int(item) for item in cluesStr.split('/')]
        else:
            clues = tat.decode_list_int(
                cluesStr,
                delta = False
            )
        knowns = tat.decode_grid_clues(size, knownsStr)
        return Towers(size, tuple(clues), knowns)


