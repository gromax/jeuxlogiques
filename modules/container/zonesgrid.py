# Grille avec zones

from modules.primitives.zones import Zones
from modules.primitives.cellgroup import CellGroup
from modules.container.container import AbstractData
import modules.tathamdecoder as tat
from typing import Self

class ZonesGrid(AbstractData):
    """
    Objet contenant les données utiles
    """
    __zonesContainer:Zones
    __zones_list:tuple[CellGroup,...]

    def __init__(self, z:Zones):
        super().__init__(z.width, z.height)
        self.__zonesContainer = z
        self.__zones_list = z.zones()

    @property
    def game_id(self) -> str:
        return self.__zonesContainer.toTathamStr()

    @classmethod
    def decode(cls, game_id:str) -> Self:
        width, height, zones_str = tat.get_with_height(game_id)
        z = Zones.makeFromStr(width, height, zones_str)
        return cls(z)

    @property
    def zones(self) -> tuple[CellGroup,...]:
        return self.__zones_list
