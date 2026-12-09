from modules.primitives.types import PAIRE, MCLUES_B, DCLUES_B
from modules.container.container import AbstractData
import modules.tathamdecoder.misc as tat
from types import MappingProxyType

class YingYang(AbstractData):
    __clues:MCLUES_B

    def __init__(
            self,
            width:int,
            height:int,
            clues:DCLUES_B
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
    def decode(cls, game_id:str) -> "YingYang":
        """
        game_id: chaîne selon jeu loopy de simon tatham
        """
        sizeStr, contentStr = game_id.split(':')
        wStr, hStr = sizeStr.split("x")
        width = int(wStr)
        height = int(hStr)
        # les éventuels nombres dans le content indiqueraient une répétition
        # on peut donc remplacer toutes les occurences de c### par "c"*###
        if "B" in contentStr or "N" in contentStr:
            contentStr = contentStr.replace("B", '1').replace("N","0")
        clues10 = tat.decode_grid_clues(
            width,
            contentStr,
            show_zero_jump = False
        )
        clues = {(i,j):bool(v) for (i,j),v in clues10.items()}
        return YingYang(width, height, clues)

