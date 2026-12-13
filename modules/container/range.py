from modules.container.container import AbstractData
import modules.tathamdecoder as tat
from modules.primitives.types import DCLUES, MCLUES
from types import MappingProxyType

# jeu range
# on a une grille et des numéros dans les cases.
# . on doit noircir des cases,
# . deux cases noires ne peuvent se toucher par un bord
# . toutes les cases blanches doivent ête connexes
# . les indices indiquent le nombre de case blanche visible horizontalement et verticalement
#   depuis la case numérotée, y compris elle-même

class Range(AbstractData):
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
        # construit un game_id version tatham
        # ex : 9x6:a3b3_7_5q9a3_9a11q10_5_8b5a
        code = tat.code_grid_clues(
            self.width,
            self.height,
            self.__clues,
            extends = "cumul"
        )
        return f"{self.width}x{self.height}:{code}"

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "distance"
    
    @property
    def clues(self) -> MCLUES:
        return self.__clues

    @classmethod
    def decode(cls, game_id:str) -> "Range":
        """
        game_id: chaîne selon jeu palisade de simon tatham
        exemple, uniquement pour les carrés : 9x6:a3b3_7_5q9a3_9a11q10_5_8b5a
        """
        width, height, contentStr = tat.get_with_height(game_id)
        clues = tat.decode_grid_clues(
            width,
            contentStr,
            extends = "cumul"
        )
        return Range(width, height, clues)