# jeu kenken
# on a une grille n x n avec des zones irrégulières
# Une zone contient un symbole d'opérateur avec un résultat
# - il faut placer des chiffres dans les cases
# - les chiffres, avec l'opérateur, permettent, quelque soit l'ordre, d'obtenir le résultat
# - les chiffres de 1 à n doivent apparaître exactement 1 fois pour chaque ligne et colonne
# - une même région a possiblement 2x le même chiffre

from modules.primitives.zones import Zones
from modules.primitives.cellgroup import CellGroup
from modules.container.container import AbstractData
from modules.tathamdecoder.misc import decode_grid_clues, code_grid_clues
import re

CLUE = tuple[str, int]

class Kenken(AbstractData):
    """
    Objet contenant les données utiles
    """
    __grid:Zones
    __zones:tuple[CellGroup,...]
    __clues:tuple[CLUE, ...]

    def __init__(self, z:Zones, clues:tuple[CLUE,...]):
        super().__init__(z.width, z.height)
        self.__grid = z
        _, _, zlst = z.zones()
        zlst.sort(key=lambda z: z.getFirstCellCoords()) # tri ordre lexicographique
        self.__zones = tuple(zlst)
        self.__clues = clues

    @property
    def game_id(self) -> str:
        return self.__grid.toTathamStr() + "," + "".join(f"{oper}{result}" for oper, result in self.__clues)

    @classmethod
    def decode(cls, game_id:str) -> "Kenken":
        """
        game_id: chaîne selon le style tatham
        """
        zonesStr, cluesStr = game_id.split(',')
        z = Zones.makeFromStr(zonesStr)
        clues = [(it[0], int(it[1:])) for it in re.findall(r"[a-z][1-9][0-9]*", cluesStr)]
        return Kenken(z, tuple(clues))

    @property
    def zones(self) -> tuple[CellGroup,...]:
         return self.__zones

    @property
    def clues(self) -> tuple[CLUE,...]:
        return self.__clues
