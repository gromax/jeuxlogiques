from modules.primitives.zones import Zones
from modules.primitives.cellgroup import CellGroup
from modules.container.container import AbstractData
import modules.tathamdecoder as tat

class Stitches(AbstractData):
    """
    Objet contenant les données utiles
    """
    __zones:Zones
    __clues: tuple[int,...]

    def __init__(self, z:Zones, clues:list[int]):
        super().__init__(z.width, z.height)
        self.__zones = z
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
        cluesStr = tat.code_list_int(
            self.__clues,
            delta=False,
        )
        return f"{self.__zones.toTathamStr()};{cluesStr}"

    def toStringDbg(self) -> str:
        """
        donne une représentation de la grille, afin de débugage
        """
        return self.__zones.toLettersTags()

    @classmethod
    def decode(cls, game_id:str) -> "Stitches":
        width, height, content_str = tat.get_with_height(game_id)
        zones_str, clues_str = content_str.split(';')
        z = Zones.makeFromStr(width, height, zones_str)
        if "," in clues_str:
            clues = [-1 if v=="" else int(v) for v in clues_str.split(',')]
        else:
            clues = tat.decode_list_int(
                clues_str,
                delta=False
            )
        return Stitches(z, clues)

    @property
    def zones(self) -> list[CellGroup]:
        _, _, z = self.__zones.zones()
        return z
