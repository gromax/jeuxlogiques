from modules.primitives.types import PAIRE
from modules.tathamdecoder.misc import code_grid_clues, decode_grid_clues

class Square:
    """
    Contient les informations de jeu
    """
    __knowns:dict[PAIRE, int]
    __size:int

    def __init__(
        self,
        size:int,
        knowns:dict[PAIRE,int]
    ):
        self.__size = size
        self.__knowns = knowns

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
        # ex: 5:2k2l
        code = code_grid_clues(
            self.width,
            self.height,
            self.knowns,
            show_zero_jump=False
        )
        return f"{self.__size}:{code}"

    @property
    def knowns(self) -> dict[PAIRE, int]:
        return self.__knowns

    @classmethod
    def decode(cls, game_id:str) -> "Square":
        sizeStr, knownsStr = game_id.split(":")
        size = int(sizeStr)
        knowns = decode_grid_clues(
            size,
            knownsStr,
            show_zero_jump=False
        )
        return Square(size, knowns)


    
    
