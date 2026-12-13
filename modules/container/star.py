from modules.primitives.zones import Zones
from modules.primitives.cellgroup import CellGroup
from modules.container.container import AbstractData
import modules.tathamdecoder as tat

class Star(AbstractData):
    """
    Objet contenant les données utiles
    """
    __zones_container:Zones
    __zones:tuple[CellGroup,...]
    __stars_per_zone:int

    def __init__(self, z:Zones, stars_per_zone:int):
        super().__init__(z.width, z.height)
        self.__zones_container = z
        self.__stars_per_zone = stars_per_zone
        _,_,zlst = z.zones()
        self.__zones = tuple(zlst)

    @property
    def game_id(self) -> str:
        return self.__zones_container.toTathamStr() + f";{self.__stars_per_zone}"

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return f"{self.__stars_per_zone}-étoile{"s" if self.__stars_per_zone>1 else ""}"

    @property
    def stars_per_zone(self)->int:
        return self.__stars_per_zone

    @classmethod
    def decode(cls, game_id:str) -> "Star":
        width, height, content_str = tat.get_with_height(game_id)
        zones_str, spz_str = content_str.split(';')
        z = Zones.makeFromStr(width, height, zones_str)
        spz = int(spz_str)
        return Star(z, spz)

    @property
    def zones(self) -> tuple[CellGroup,...]:
        return self.__zones
