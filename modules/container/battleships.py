import modules.tathamdecoder as tat
from modules.container.container import AbstractData
from types import MappingProxyType
from collections.abc import Mapping
from modules.primitives.types import PAIRE

from enum import Enum

class BattlePart(Enum):
    MIDDLE = "M"
    SINGLE = "S"
    LEFT = "L"
    UP = "U"
    DOWN = "D"
    RIGHT = "R"
    WATER = "W"
    @classmethod
    def from_index(cls, index:int) -> "BattlePart":
        try:
            return cls("MSLUDRW"[index])
        except IndexError:
            raise ValueError(f"Invalid BattlePart index: {index}") from None
    def to_index(self) -> int:
        return "MSLUDRW".index(self.value)
    def __str__(self) -> str:
        return self.value

BATTLE_CLUES = Mapping[PAIRE,BattlePart]

class Battleships(AbstractData):
    __ships:tuple[int,...] # bateaux à mettre
    __clues:tuple[int,...] # indices top et right
    __knowns:BATTLE_CLUES # indices des cloisons traversées

    def __init__(
            self,
            width:int,
            height:int,
            ships:tuple[int,...],
            clues:tuple[int,...],
            knowns:dict[PAIRE,BattlePart]
        ):
        super().__init__(width,height)
        self.__ships = ships
        self.__clues = clues
        self.__knowns = MappingProxyType(knowns.copy())

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 15x15:bcaececfcgbebbdbac_cn_bra__bd__eqgefddaiab_ckb,2,4,2,4,2,4,3,4,3,2,4,1,4,3,3,4,3,3,3,4,2,4,3,3,3,2,2,2,2,5
        knowns_str = tat.code_grid_clues(
            self.width,
            self.height,
            {key:item.to_index() for key, item in self.knowns.items()},
            extends="cumul",
            show_zero_jump=False,
            count_empty_spaces=True

        )
        clues_str = tat.code_list_int(
            self.__clues,
            delta = False
        )
        ships_str = tat.code_list_int(
            self.ships,
            delta = False
        )
        return f"{self.width}x{self.height}:{ships_str},{clues_str},{knowns_str}"

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "bataille navale"
    
    @property
    def ships(self) -> tuple[int,...]:
        return self.__ships
    
    @property
    def top(self) -> tuple[int,...]:
        return self.__clues[:self.width]
    
    @property
    def right(self) -> tuple[int,...]:
        return self.__clues[self.width:]

    @property
    def knowns(self) -> BATTLE_CLUES:
        return self.__knowns

    @classmethod
    def decode(cls, game_id:str) -> "Battleships":
        width, height, content_str = tat.get_with_height(game_id)
        ships_str, clues_str, knowns_str = content_str.split(',')
        knowns_brut = tat.decode_grid_clues(
            width,
            knowns_str,
            extends="cumul",
            show_zero_jump=False,
            count_empty_spaces=True
        )
        knowns = {
            key:BattlePart.from_index(index)
            for key, index in knowns_brut.items()
        }
        clues = tat.decode_list_int(
            clues_str,
            delta = False
        )
        ships = tat.decode_list_int(
            ships_str,
            delta = False
        )
        return Battleships(width, height, tuple(ships), tuple(clues), knowns)