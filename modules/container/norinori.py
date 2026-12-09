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
import modules.tathamdecoder as tat

class Norinori(AbstractData):
    """
    Objet contenant les données utiles
    """
    __zonesContainer:Zones
    __zones_list:tuple[CellGroup,...]


    def __init__(self, z:Zones):
        super().__init__(z.width, z.height)
        self.__zonesContainer = z
        _, _, z_list = z.zones()
        self.__zones_list = tuple(z_list)

    @property
    def game_id(self) -> str:
        return self.__zonesContainer.toTathamStr()

    @classmethod
    def decode(cls, game_id:str) -> "Norinori":
        """
        game_id: chaîne selon le style tatham
        """
        width, height, zones_str = tat.get_with_height(game_id)
        z = Zones.makeFromStr(width, height, zones_str)
        return Norinori(z)

    @property
    def zones(self) -> tuple[CellGroup,...]:
        return self.__zones_list
