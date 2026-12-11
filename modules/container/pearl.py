from modules.primitives.types import DCLUES_B, MCLUES_B
from modules.primitives.types import PAIRE
from modules.container.container import AbstractData
import modules.tathamdecoder as tat
from types import MappingProxyType

class Pearl(AbstractData):
    __clues:MCLUES_B
    def __init__(
            self,
            width:int,
            height:int,
            clues:DCLUES_B # True pour black
        ):
        super().__init__(width,height)
        self.__clues = MappingProxyType(clues.copy())

    @property
    def game_id(self) -> str:
        """
        produit un id à la tatham : wxh:cBaNN...
        """
        clues10 = {(i,j):int(v) for (i,j),v in self.__clues.items()}
        cluesStr = tat.code_grid_clues(
            self.width,
            self.height,
            clues10,
            show_zero_jump=False
        )
        return f"{self.width}x{self.height}:{cluesStr}"
    
    @property
    def clues(self) -> MCLUES_B:
        return self.__clues

    @classmethod
    def decode(cls, game_id:str) -> "Pearl":
        """
        game_id: chaîne selon jeu pearl de simon tatham
        exemple : 12x8:nBaWcWWWeWWBeWWWfBfWWbWaBcWBWcWaBmBbBWaBWWc
        """
        width, height, contentStr = tat.get_with_height(game_id)
        if "B" in contentStr or "W" in contentStr:
            contentStr = contentStr.replace("B", '1').replace("W","0")
        clues10 = tat.decode_grid_clues(
            width,
            contentStr,
            show_zero_jump = False
        )
        clues = {(i,j):bool(v) for (i,j),v in clues10.items()}
        return Pearl(width, height, clues)

