from modules.primitives.types import PAIRE
from modules.container.container import AbstractData
import modules.tathamdecoder as tat

class Square(AbstractData):
    """
    Contient les informations de jeu
    """
    __knowns:dict[PAIRE, int]

    def __init__(
        self,
        size:int,
        knowns:dict[PAIRE,int]
    ):
        super().__init__(size, size)
        self.__knowns = knowns

    @property
    def game_id(self) -> str:
        # Forme :
        # ex: 5:2k2l
        code = tat.code_grid_clues(
            self.width,
            self.height,
            self.knowns,
            show_zero_jump=False
        )
        return f"{self.width}:{code}"

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "carré"

    @property
    def knowns(self) -> dict[PAIRE, int]:
        return self.__knowns

    @classmethod
    def decode(cls, game_id:str) -> "Square":
        size, _, knownsStr = tat.get_with_height(game_id)
        knowns = tat.decode_grid_clues(
            size,
            knownsStr,
            show_zero_jump=False
        )
        return Square(size, knowns)


    
    
