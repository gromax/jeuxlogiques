from modules.primitives.types import DCLUES, MCLUES
from modules.primitives.types import PAIRE
from modules.container.container import AbstractData
import modules.tathamdecoder as tat
from types import MappingProxyType

class Palisade(AbstractData):
    __zoneSize:int
    __clues:MCLUES

    def __init__(
            self,
            width:int,
            height:int,
            zoneSize:int,
            clues:DCLUES
        ):
        super().__init__(width, height)
        self.__zoneSize = zoneSize
        self.__clues = MappingProxyType(clues.copy())

    @property
    def zoneSize(self) -> int:
        return self.__zoneSize

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 5x5n5:a1c2c123a2
        clues_str = tat.code_grid_clues(
            self.width,
            self.height,
            self.clues,
            show_zero_jump=False
        )
        return f"{self.width}x{self.height}n{self.__zoneSize}:{clues_str}"

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return f"palissade - zones de {self.__zoneSize}"

    @property
    def clues(self) -> MCLUES:
        return self.__clues

    @classmethod
    def decode(cls, game_id:str) -> "Palisade":
        """
        game_id: chaîne selon jeu palisade de simon tatham
        exemple, uniquement pour les carrés : 10x8n8:a22d3c1b3022a3c3a2b02b2b1b31a1d2b
        """
        gridStr, contentStr = game_id.split(':')
        sizeStr,nStr = gridStr.split("n")
        wStr, hStr = sizeStr.split("x")
        width = int(wStr)
        height = int(hStr)
        zoneSize = int(nStr)
        assert (width*height)%zoneSize == 0, "la taille de zone doit diviser la taille de la grille"
        clues = tat.decode_grid_clues(
            width,
            contentStr,
            show_zero_jump=False
        )
        return Palisade(width, height, zoneSize, clues)