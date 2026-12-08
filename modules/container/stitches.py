from modules.primitives.zones import Zones
from modules.primitives.cellgroup import CellGroup

class Stitches:
    """
    Objet contenant les données utiles
    """
    _zones:Zones
    _clues: tuple[int,...]

    def __init__(self, z:Zones, clues:list[int]):
        self._zones = z
        self._clues = tuple(clues)

    @property
    def width(self) -> int:
        return self._zones.width

    @property
    def height(self) -> int:
        return self._zones.height

    @property
    def clues(self) -> tuple[int,...]:
        return self._clues

    @property
    def top(self) -> tuple[int,...]:
        return self._clues[:self.width]

    @property
    def left(self) -> tuple[int,...]:
        return self._clues[self.width:]

    @property
    def game_id(self) -> str:
        return self._zones.toTathamStr() + ";" + ",".join(["" if item ==-1 else str(item) for item in self._clues])

    def toStringDbg(self) -> str:
        """
        donne une représentation de la grille, afin de débugage
        """
        return self._zones.toLettersTags()

    @classmethod
    def decode(cls, game_id:str) -> "Stitches":
        """
        game_id: chaîne selon le style tatham
        """
        zones_str, clues_str = game_id.split(';')
        z = Zones.makeFromStr(zones_str)
        clues = [-1 if v=="" else int(v) for v in clues_str.split(',')]
        return Stitches(z, clues)

    @property
    def zones(self) -> list[CellGroup]:
        _, _, z = self._zones.zones()
        return z
