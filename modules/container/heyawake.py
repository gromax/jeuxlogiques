# jeu heyawake
# on a une grille avec des zones irrégulières
# il faut noircir des cases :
# - deux cases noires ne peuvent avoir de bord en commun
# - un indice placé dans une région indique le nombre de cases noires de la région
# - une bande blanche ne peut passer plus d'une frontière
# - les cases blanches sont connexes


from modules.primitives.zones import Zones
from modules.primitives.cellgroup import CellGroup
from modules.container.container import AbstractData
from modules.tathamdecoder.misc import decode_grid_clues, code_grid_clues

class Heyawake(AbstractData):
    """
    Objet contenant les données utiles
    """
    __zones:Zones
    __clues:dict[tuple[int,int],int]

    def __init__(self, z:Zones, clues:dict[tuple[int,int],int]):
        super().__init__(z.width, z.height)
        self.__zones = z
        self.__clues = clues.copy()

    @property
    def game_id(self) -> str:
        return self.__zones.toTathamStr() + ";" + code_grid_clues(self.width, self.height, self.__clues)

    def toStringDbg(self) -> str:
        """
        donne une représentation de la grille, afin de débugage
        """
        return self.__zones.toLettersTags()

    @classmethod
    def decode(cls, game_id:str) -> "Heyawake":
        """
        game_id: chaîne selon le style tatham
        """
        zonesStr, cluesStr = game_id.split(';')
        z = Zones.makeFromStr(zonesStr)
        clues = decode_grid_clues(z.width, cluesStr)
        return Heyawake(z, clues)

    @property
    def zones(self) -> list[CellGroup]:
        _, _, z = self.__zones.zones()
        return z

    @property
    def clues(self) -> dict[tuple[int,int],int]:
        return self.__clues.copy()
