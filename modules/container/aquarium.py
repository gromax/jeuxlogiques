from modules.primitives.zones import Zones
from modules.primitives.cellgroup import CellGroup
from modules.container.container import AbstractData
import modules.tathamdecoder as tat

class Aquarium(AbstractData):
    """
    Objet contenant les données utiles
    """
    __zonesContainer:Zones
    __zones_list:tuple[CellGroup,...]
    __clues: tuple[int,...]

    def __init__(self, z:Zones, clues:list[int]):
        super().__init__(z.width, z.height)
        self.__zonesContainer = z
        _,_,zlst = z.zones()
        self.__zones_list = tuple(zlst)
        self.__clues = tuple(clues)

    @property
    def clues(self) -> tuple[int,...]:
        return self.__clues

    @property
    def top(self) -> tuple[int,...]:
        return self.__clues[:self.width]

    @property
    def left(self) -> tuple[int,...]:
        return self.__clues[self.width:]

    @property
    def game_id(self) -> str:
        clues_str = tat.code_list_int(
            self.__clues,
            delta=False
        )
        return f"{self.__zonesContainer.toTathamStr()};{clues_str}"

    @classmethod
    def decode(cls, game_id:str) -> "Aquarium":
        """
        game_id: chaîne selon le style tatham
        """
        width, height, contentStr = tat.get_with_height(game_id)
        zones_str, clues_str = contentStr.split(';')
        z = Zones.makeFromStr(width, height, zones_str)
        if "," in clues_str:
            clues = [-1 if v=="" else int(v)  for v in clues_str.split(',')]
        else:
            clues = tat.decode_list_int(
                clues_str,
                delta = False
            )
        return Aquarium(z, clues)

    @property
    def zones(self) -> tuple[CellGroup,...]:
        return self.__zones_list
