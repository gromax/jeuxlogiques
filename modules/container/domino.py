# jeu domino
# on a une grille et des numéros dans les cases.
# les items correspondent à des dominos
# on doit marquer les dominos, c'est dire associer les cases par paires
# de sorte qu'un domino ne se répète jamais

import modules.tathamdecoder.misc as tat
from modules.container.container import AbstractData

class Domino(AbstractData):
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
        # ex : 9x9:1,2,3...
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
    def decode(cls, game_id:str) -> "Domino":
        """
        game_id: chaîne codant le jeu
        """
        width, height, contentStr = tat.get_with_height(game_id)
        clues = tat.decode_list_int(
            contentStr,
            delta=False,
            z_extends=False
        )
        return Domino(width, height, tuple(clues))