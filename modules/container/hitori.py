# jeu hitori
# on a une grille et des numéros dans les cases.
# on doit placer des cases noires, couvrant des numéros,
# deux cases noires ne peuvent avoir de bord en commun,
# les cases laissées blanches doivent être connexes,
# un numéro ne doit pas apparaître qu'une fois au plus par ligne et colonne
# (il faut donc cacher les doublons avec les cases noires)

import modules.tathamdecoder as tat
from modules.container.container import AbstractData
import re
class Hitori(AbstractData):
    __clues:tuple[int,...]

    def __init__(
            self,
            width:int,
            height:int,
            clues:tuple[int,...]
        ):
        super().__init__(width,height)
        self.__clues = clues

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 9x9:abc
        clues_str = tat.code_list_int(
            self.__clues,
            z_extends=False,
            delta=False
        )
        return f"{self.width}x{self.height}:{clues_str}"

    
    @property
    def clues(self) -> tuple[int,...]:
        return self.__clues

    @classmethod
    def decode(cls, game_id:str) -> "Hitori":
        """
        game_id: chaîne codant le jeu
        """
        sizeStr, contentStr = game_id.split(':')
        wStr, hStr = sizeStr.split("x")
        width = int(wStr)
        height = int(hStr)
        if re.match("^[0-9]*$", contentStr):
            clues = tuple([int(car) for car in contentStr])
        else:
            clues = tat.decode_list_int(
                contentStr,
                delta=False,
                z_extends=False
            )
        return Hitori(width, height, tuple(clues))