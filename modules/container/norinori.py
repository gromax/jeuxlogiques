# jeu norinori
# on a une grille avec des zones irrégulières
# il faut noircir des cases :
# - les cases noires vont toujours par paire, avec un bord commun, formant un domino
# - deux dominos ne peuvent avoir de bord commun
# - chaque région doit avoir 2 cases noircies
# - un domino peut être entièrement dans une région ou être à cheval sur une frontière


from modules.primitives.zones import Zones
from modules.primitives.cellgroup import CellGroup
from modules.container.container import AbstractData

class Norinori(AbstractData):
    """
    Objet contenant les données utiles
    """
    __zones:Zones

    def __init__(self, z:Zones):
        super().__init__(z.width, z.height)
        self.__zones = z

    @property
    def game_id(self) -> str:
        return self.__zones.toTathamStr()

    def toStringDbg(self) -> str:
        """
        donne une représentation de la grille, afin de débugage
        """
        return self.__zones.toLettersTags()

    @classmethod
    def decode(cls, game_id:str) -> "Norinori":
        """
        game_id: chaîne selon le style tatham
        """
        z = Zones.makeFromStr(game_id)
        return Norinori(z)

    @property
    def zones(self) -> list[CellGroup]:
        _, _, z = self.__zones.zones()
        return z
