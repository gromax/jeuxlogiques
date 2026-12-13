from modules.primitives.types import PAIRE
from modules.container.container import AbstractData
import modules.tathamdecoder as tat

class Galaxy(AbstractData):
    __stars:tuple[PAIRE,...]

    def __init__(
            self,
            width:int,
            height:int,
            stars:tuple[PAIRE, ...]|list[PAIRE]
        ):
        super().__init__(width,height)
        self.__stars = tuple(stars)

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 7x7:akisdznfrqtkh
        S = 2*self.width - 1
        # les coordonnées sont doublées pour conserver des entiers
        indexes = [iline*S+icol for (iline,icol) in self.__stars]
        stars_str = tat.code_list_int(
            indexes,
            z_extends=True,
            count_empty_spaces=False
        )
        return f"{self.width}x{self.height}:{stars_str}"

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "galaxies"
    
    @property
    def stars(self) -> tuple[PAIRE, ...]:
        return self.__stars
    
    @classmethod
    def decode(cls, game_id:str) -> "Galaxy":
        """
        game_id: chaîne selon jeu galaxy de simon tatham
        ex: 7x7:akisdznfrqtkh
        """
        width, height, content_str = tat.get_with_height(game_id)
        stars_indexes = tat.decode_list_int(
            content_str,
            z_extends = True,
            count_empty_spaces = False
        )
        S = 2*width-1
        stars = [(index//S, index%S) for index in stars_indexes]
        return Galaxy(width, height, stars)