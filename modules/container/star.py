from modules.primitives.zones import Zones
from modules.primitives.cellgroup import CellGroup

class Star:
    """
    Objet contenant les données utiles
    """
    __zones:Zones
    __stars_per_zone:int

    def __init__(self, z:Zones, stars_per_zone:int):
        self.__zones = z
        self.__stars_per_zone = stars_per_zone

    @property
    def width(self) -> int:
        return self.__zones.width

    @property
    def height(self) -> int:
        return self.__zones.height

    @property
    def game_id(self) -> str:
        return self.__zones.toTathamStr() + f";{self.__stars_per_zone}"

    @property
    def stars_per_zone(self)->int:
        return self.__stars_per_zone

    def toStringDbg(self) -> str:
        """
        donne une représentation de la grille, afin de débugage
        """
        return self.__zones.toLettersTags()

    @classmethod
    def decode(cls, game_id:str) -> "Star":
        """
        game_id: chaîne selon le style tatham
        """
        zonesStr, spzStr = game_id.split(';')
        z = Zones.makeFromStr(zonesStr)
        spz = int(spzStr)
        return Star(z, spz)

    @property
    def zones(self) -> list[CellGroup]:
        _, _, z = self.__zones.zones()
        return z
