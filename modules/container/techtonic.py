# jeu techtonic
# on a une grille avec des zones irrégulières
# Une zone contient n cases (pas identique pour tous)
# - chaque case doit être remplie par un nombre de 1 à n (le n de la zone)
# - chaque nombre présent une fois et une seule
# - deux occurences du même nombre ne peuvent être voisines, même en diagonale.

from modules.primitives.zones import Zones
from modules.primitives.cellgroup import CellGroup
from modules.container.container import AbstractData
import modules.tathamdecoder as tat

class Techtonic(AbstractData):
    """
    Objet contenant les données utiles
    """
    __zones:Zones
    __clues:dict[tuple[int,int], int]

    def __init__(self, z:Zones, clues:dict[tuple[int,int],int]):
        super().__init__(z.width, z.height)
        self.__zones = z
        self.__clues = clues

    @property
    def game_id(self) -> str:
        clues_str = tat.code_grid_clues(self.width, self.height, self.__clues)
        return f"{self.__zones.toTathamStr()};{clues_str}"

    def toStringDbg(self) -> str:
        """
        donne une représentation de la grille, afin de débugage
        """
        return self.__zones.toLettersTags()

    @classmethod
    def decode(cls, game_id:str) -> "Techtonic":
        width, height, content_str = tat.get_with_height(game_id)
        zones_str, clues_str = content_str.split(';')
        z = Zones.makeFromStr(width, height, zones_str)
        clues = tat.decode_grid_clues(z.width, clues_str)
        return Techtonic(z, clues)

    @property
    def zones(self) -> list[CellGroup]:
        _, _, z = self.__zones.zones()
        return z

    @property
    def clues(self) -> dict[tuple[int,int],int]:
        return self.__clues.copy()
