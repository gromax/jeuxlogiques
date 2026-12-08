from modules.primitives.types import PAIRE
from modules.container.container import AbstractData
from modules.tathamdecoder.misc import code_grid_clues, decode_grid_clues

class YingYang(AbstractData):
    __clues:dict[PAIRE, bool]

    def __init__(
            self,
            width:int,
            height:int,
            clues:dict[PAIRE, bool]
        ):
        super().__init__(width,height)
        self.__clues = clues.copy()

    @property
    def game_id(self) -> str:
        """
        produit un id à la tatham : wxh:cBaNN...
        """
        clues10 = {(i,j):int(v) for (i,j),v in self.__clues.items()}
        cluesStr = code_grid_clues(
            self.width,
            self.height,
            clues10,
            show_zero_jump=False
        )
        return f"{self.width}x{self.height}:{cluesStr}"
    
    @property
    def clues(self) -> dict[PAIRE, bool]:
        return self.__clues.copy()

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
        clues10 = decode_grid_clues(
            width,
            contentStr,
            show_zero_jump = False
        )
        clues = {(i,j):bool(v) for (i,j),v in clues10.items()}
        return YingYang(width, height, clues)

