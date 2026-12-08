from modules.primitives.types import PAIRE
from modules.tathamdecoder.misc import code_grid_clues, decode_grid_clues

# jeu range
# on a une grille et des numéros dans les cases.
# . on doit noircir des cases,
# . deux cases noires ne peuvent se toucher par un bord
# . toutes les cases blanches doivent ête connexes
# . les indices indiquent le nombre de case blanche visible horizontalement et verticalement
#   depuis la case numérotée, y compris elle-même

class Range:
    __width:int
    __height:int
    __clues:dict[PAIRE, int]

    def __init__(
            self,
            width:int,
            height:int,
            clues:dict[PAIRE, int]
        ):
        self.__width = width
        self.__height = height
        self.__clues = clues.copy()

    @property
    def width(self) -> int:
        return self.__width

    @property
    def height(self) -> int:
        return self.__height

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 9x6:a3b3_7_5q9a3_9a11q10_5_8b5a
        code = code_grid_clues(self.__width, self.__height, self.__clues)
        return f"{self.__width}x{self.__height}:{code}"
    
    @property
    def clues(self) -> dict[PAIRE, int]:
        return self.__clues.copy()

    @classmethod
    def decode(cls, game_id:str) -> "Range":
        """
        game_id: chaîne selon jeu palisade de simon tatham
        exemple, uniquement pour les carrés : 9x6:a3b3_7_5q9a3_9a11q10_5_8b5a
        """
        sizeStr, contentStr = game_id.split(':')
        wStr, hStr = sizeStr.split("x")
        width = int(wStr)
        height = int(hStr)
        clues = decode_grid_clues(width, contentStr)
        return Range(width, height, clues)