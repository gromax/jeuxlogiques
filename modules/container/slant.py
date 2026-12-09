from modules.primitives.types import PAIRE
from modules.container.container import AbstractData
import modules.tathamdecoder.misc as tat

class Slant(AbstractData):
    """
    Contient les informations de jeu
    """
    __clues:dict[PAIRE, int]
    __width:int
    __height:int

    def __init__(
        self,
        width:int,
        height:int,
        clues:dict[PAIRE, int]
    ):
        super().__init__(width,height)
        self.__clues = clues


    @property
    def game_id(self) -> str:
        # Forme : WxH:séquence
        # dans la séquence, une lettre indique un nombre de cases vides, un chiffre est une case connue
        # attention : les indces étant dans le coins, c'est sur une grille de (width+1)x(height+1) cases
        W = self.width + 1
        H = self.height + 1
        clues_str = tat.code_grid_clues(
            W,
            H,
            self.__clues,
            show_zero_jump = False
        )
        return f"{self.__width}x{self.__height}:{clues_str}"

    @property
    def clues(self) -> dict[PAIRE, int]:
        return self.__clues.copy()

    @classmethod
    def decode(cls, game_id:str) -> "Slant":
        """
        game_id: chaîne selon jeu keen de simon tatham
        """
        width, height, contentStr = tat.get_with_height(game_id)
        constraints = tat.decode_grid_clues(
            width+1,
            contentStr,
            show_zero_jump = False
        )
        return Slant(width, height, constraints)

