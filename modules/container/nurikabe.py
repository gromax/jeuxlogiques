from modules.primitives.types import PAIRE
from modules.container.container import AbstractData
from modules.tathamdecoder.misc import code_grid_clues, decode_grid_clues

class Nurikabe(AbstractData):
    __clues:dict[PAIRE, int]

    def __init__(
            self,
            width:int,
            height:int,
            clues:dict[PAIRE, int]
        ):
        super().__init__(width,height)
        self.__clues = clues.copy()

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        return f"{self.width}x{self.height}:{code_grid_clues(self.width, self.height, self.__clues,extends="z")}"

    @property
    def clues(self) -> dict[PAIRE, int]:
        return self.__clues.copy()

    @classmethod
    def decode(cls, game_id:str) -> "Nurikabe":
        """
        renvoie un objet Data à partir d'un code
        """
        sizeStr, cluesStr = game_id.split(":")
        wStr,hStr = sizeStr.split("x")
        width = int(wStr)
        height = int(hStr)
        clues = decode_grid_clues(width, cluesStr, extends="z")
        return Nurikabe(width, height, clues)
