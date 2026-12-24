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
from modules.primitives.types import MCLUES, DCLUES
import modules.tathamdecoder as tat
from types import MappingProxyType

class Heyawake(AbstractData):
    """
    Objet contenant les données utiles
    """
    __zonesContainer:Zones
    __zones_list:tuple[CellGroup,...]
    __clues:MCLUES

    def __init__(self, z:Zones, clues:DCLUES):
        super().__init__(z.width, z.height)
        self.__zonesContainer = z
        self.__zones_list = z.zones()
        self.__clues = MappingProxyType(clues.copy())

    @property
    def game_id(self) -> str:
        clues_str = tat.code_grid_clues(
            self.width,
            self.height,
            self.__clues
        )
        return f"{self.__zonesContainer.toTathamStr()};{clues_str}"

    @classmethod
    def decode(cls, game_id:str) -> "Heyawake":
        width, height, contentStr = tat.get_with_height(game_id)
        zones_str, clues_str = contentStr.split(';')
        z = Zones.makeFromStr(width, height, zones_str)
        clues = tat.decode_grid_clues(z.width, clues_str)
        return Heyawake(z, clues)

    @property
    def zones(self) -> tuple[CellGroup,...]:
        return self.__zones_list

    @property
    def clues(self) -> MCLUES:
        return self.__clues

    def __get_zone(self, iline, icol) -> CellGroup:
        for z in self.zones:
            if z.has(iline,icol):
                return z
        raise ValueError(f"({iline},{icol}) introuvable dans les zones.")

    def doubled_clues(self) -> dict[tuple[int,int],int] :
        """
        Il s'agit de fournir un dict des clues doublées
        car pour le tex il gênant de devoir noircir l'indice
        """
        base = {key:value for key,value in self.clues.items()}
        for iline, icol in self.clues:
            # repérage de la bonne zone
            v = self.__clues[iline,icol]
            if v <= 1:
                # pas besoin de doubler un 0 ou un 1
                continue
            z = self.__get_zone(iline,icol)
            for i,j in z.coords():
                if (i,j) != (iline,icol):
                    base[i,j] = base[iline,icol]
                    break
        return base

