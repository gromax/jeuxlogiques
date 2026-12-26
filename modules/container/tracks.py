from modules.primitives.direction import Direction
from modules.primitives.types import PAIRE
from modules.container.container import AbstractData
import modules.tathamdecoder as tat
from types import MappingProxyType
from collections.abc import Mapping

Symbol = tuple[Direction, Direction]
RAIL_CLUES = Mapping[PAIRE,Symbol]


class Tracks(AbstractData):
    __rails:RAIL_CLUES
    __clues:tuple[int,...]
    __AB:PAIRE
    __inout:tuple[str, ...]

    TAGS:dict[int,Symbol] = {
        1 : (Direction.DOWN, Direction.UP), # Vertical
        6 : (Direction.LEFT, Direction.UP), # coude L-U
        2 : (Direction.LEFT, Direction.DOWN), # coude L-D
        5 : (Direction.LEFT, Direction.RIGHT), # horizontal
        3 : (Direction.RIGHT, Direction.UP), # coude R-U
        9 : (Direction.RIGHT, Direction.DOWN) # coude L-D
    }

    def __init__(
            self,
            width:int,
            height:int,
            rails:dict[PAIRE,Symbol],
            clues:list[int],
            AB:list[int]
        ):
        super().__init__(width,height)
        self.__rails = MappingProxyType(rails.copy())
        self.__clues = tuple(clues)
        assert len(AB) == 2
        self.__AB = (AB[0],AB[1]) # indices des clues avec entrée/sortie A et B
        # A est toujours le grand des 2
        self.__inout = tuple([
            'A' if i == max(AB) else 'B' if i == min(AB) else '' for i in range(width+height)
        ])

    @property
    def AB(self) -> PAIRE:
        return self.__AB

    @property
    def A(self) -> PAIRE:
        """
        renvoie la position (line,icol) de A
        """
        i = max(self.__AB)
        return i - self.width, -1 # A toujours sur le côté gauche
    
    @property
    def B(self) -> PAIRE:
        """
        renvoie la position (line,icol) de B
        """
        i = min(self.__AB)
        return self.height, i # A toujours en bas

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "chemin de fer"

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 8x8:zl6a6b3m9f,2,S3,3,3,3,4,8,6,2,2,2,4,8,S6,2,6
        rails_str = tat.code_grid_clues(
            self.width,
            self.height,
            {(i,j):Tracks.symbol_to_tag(v) for (i,j),v in self.__rails.items()},
            show_zero_jump=False,
            extends = "cumul"
        )
        clues_str = tat.code_list_int(
            self.__clues,
            delta = False
        )
        end_points = tat.code_list_int(
            self.__AB,
            delta = False
        )
        return f"{self.width}x{self.height}:{rails_str},{clues_str},{end_points}"

    @classmethod
    def symbol_to_tag(cls, symbol:Symbol) -> int:
        sym = (symbol[1], symbol[0]) # symétrique
        for tag in cls.TAGS:
            if cls.TAGS[tag] == symbol or cls.TAGS[tag] == sym:
                return tag
        return -1

    @property
    def rails(self) -> RAIL_CLUES:
        return self.__rails

    def curved_rails(self) -> dict[PAIRE, Symbol]:
        return {
            key:item
            for key,item in self.__rails.items()
            if item != self.TAGS[1] and item != self.TAGS[5]
        }

    def straight_rails(self) -> dict[PAIRE, Symbol]:
        return {
            key:item
            for key,item in self.__rails.items()
            if item == self.TAGS[1] or item == self.TAGS[5]
        }


    @property
    def top(self) -> tuple[int,...]:
        return self.__clues[:self.width]
    
    @property
    def right(self) -> tuple[int,...]:
        return self.__clues[self.width:]

    @property
    def clues(self) -> tuple[int,...]:
        return self.__clues

    @property
    def left(self) -> tuple[str,...]:
        # renvoie les symboles d'entrée sortie
        return self.__inout[self.width:]

    @property
    def bottom(self) -> tuple[str,...]:
        return self.__inout[:self.width]


    @classmethod
    def decode(cls, game_id:str) -> "Tracks":
        """
        game_id: chaîne selon jeu Tracks
        ex: 8x8:zl6a6b3m9f,2,S3,3,3,3,4,8,6,2,2,2,4,8,S6,2,6
        """
        width, height, content_str = tat.get_with_height(game_id)
        parts = content_str.split(',')

        rails_str = parts[0].replace("A", "1").replace("C", "2")
        railsBrut = tat.decode_grid_clues(
            width,
            rails_str,
            show_zero_jump=False,
            extends = "cumul"
        )
        rails = {(i,j):Tracks.TAGS[v] for (i,j),v in railsBrut.items()}
        
        clues_brut = parts[1:]
        if len(clues_brut) == 2:
            # version modifiée
            clues = tat.decode_list_int(
                clues_brut[0],
                delta=False
            )
            AB = tat.decode_list_int(
                clues_brut[1],
                delta = False
            )
        else:
            # version tatham
            AB = []
            clues:list[int] = []
            for index, item in enumerate(clues_brut):
                if item.startswith("S"):
                    AB.append(index)
                    item = item[1:].strip()
                if item == "":
                    clues.append(-1)
                else:
                    clues.append(int(item))
        assert len(clues) == width + height, "taille ne correspond pas aux indices"
        assert len(AB) == 2, "nombre de sorties incohérent"
       
        return Tracks(width, height, rails, clues, AB)