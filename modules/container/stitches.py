from modules.primitives.zones import Zones
from modules.primitives.cellgroup import CellGroup
from modules.container.container import AbstractData
import modules.tathamdecoder as tat

class Stitches(AbstractData):
    """
    Objet contenant les données utiles
    """
    __zones_container:Zones
    __clues: tuple[int,...]
    __coutures:int
    __zones: tuple[CellGroup,...]

    def __init__(self, z:Zones, clues:list[int], coutures:int):
        super().__init__(z.width, z.height)
        self.__zones_container = z
        self.__clues = tuple(clues)
        self.__coutures = coutures
        _, _, zlst = z.zones()
        self.__zones = tuple(zlst)

    @property
    def clues(self) -> tuple[int,...]:
        return self.__clues

    @property
    def coutures(self) -> int:
        return self.__coutures

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return f"coutures à {self.__coutures} point{"s" if self.__coutures>1 else ""}"

    @property
    def top(self) -> tuple[int,...]:
        return self.__clues[:self.width]

    @property
    def left(self) -> tuple[int,...]:
        return self.__clues[self.width:]

    @property
    def game_id(self) -> str:
        cluesStr = tat.code_list_int(
            self.__clues,
            delta=False,
        )
        return f"{self.__zones_container.toTathamStr()};{cluesStr};{self.coutures}"

    @classmethod
    def decode(cls, game_id:str) -> "Stitches":
        width, height, content_str = tat.get_with_height(game_id)
        zones_str, clues_str, coutures_str = content_str.split(';')
        z = Zones.makeFromStr(width, height, zones_str)
        if "," in clues_str:
            clues = [-1 if v=="" else int(v) for v in clues_str.split(',')]
        else:
            clues = tat.decode_list_int(
                clues_str,
                delta=False
            )
        return Stitches(z, clues, int(coutures_str))

    @property
    def zones(self) -> tuple[CellGroup,...]:
        return self.__zones
