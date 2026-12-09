from modules.container.container import AbstractData
import modules.tathamdecoder.misc as tat
from types import MappingProxyType
from modules.primitives.types import MCLUES, DCLUES

class Nurikabe(AbstractData):
    __clues:MCLUES

    def __init__(
            self,
            width:int,
            height:int,
            clues:DCLUES
        ):
        super().__init__(width,height)
        self.__clues = MappingProxyType(clues.copy())

    @property
    def game_id(self) -> str:
        clues_str = tat.code_grid_clues(
            self.width,
            self.height,
            self.__clues,extends="z"
        )
        return f"{self.width}x{self.height}:{clues_str}"

    @property
    def clues(self) -> MCLUES:
        return self.__clues

    @classmethod
    def decode(cls, game_id:str) -> "Nurikabe":
        """
        renvoie un objet Data à partir d'un code
        """
        width, height, cluesStr = tat.get_with_height(game_id)
        clues = tat.decode_grid_clues(width, cluesStr, extends="z")
        return Nurikabe(width, height, clues)
