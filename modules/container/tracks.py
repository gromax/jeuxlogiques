from modules.primitives.direction import Direction
from modules.primitives.types import PAIRE
from modules.container.container import AbstractData
from modules.tathamdecoder.misc import code_grid_clues, decode_grid_clues


Symbol = tuple[Direction, Direction]

class Tracks(AbstractData):
    __rails:dict[PAIRE, Symbol]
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
        self.__rails = rails.copy()
        self.__clues = tuple(clues)
        assert len(AB) == 2
        self.__AB = (AB[0],AB[1]) # indices des clues avec entrée/sortie A et B
        # A est toujours le grand petit des 2
        self.__inout = tuple([
            'A' if i == max(AB) else 'B' if i == min(AB) else '' for i in range(width+height)
        ])

    @property
    def AB(self) -> PAIRE:
        return self.__AB

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 8x8:zl6a6b3m9f,2,S3,3,3,3,4,8,6,2,2,2,4,8,S6,2,6
        railsStr = code_grid_clues(
            self.width,
            self.height,
            {(i,j):Tracks.symbol_to_tag(v) for (i,j),v in self.__rails.items()},
            show_zero_jump=False
        )
        cluesList = [f"S{clue}" if index in self.__AB else str(clue) for index, clue in enumerate(self.__clues)]
        return f"{self.width}x{self.height}:{railsStr},{",".join(cluesList)}"

    @classmethod
    def symbol_to_tag(cls, symbol:Symbol) -> int:
        sym = (symbol[1], symbol[0]) # symétrique
        for tag in cls.TAGS:
            if cls.TAGS[tag] == symbol or cls.TAGS[tag] == sym:
                return tag
        return -1

    @property
    def rails(self) -> dict[PAIRE, Symbol]:
        return self.__rails.copy()
    
    @property
    def top(self) -> tuple[int,...]:
        return self.__clues[:self.__width]
    
    @property
    def right(self) -> tuple[int,...]:
        return self.__clues[self.__width:]

    @property
    def clues(self) -> tuple[int,...]:
        return self.__clues

    @property
    def left(self) -> tuple[str,...]:
        # renvoie les symboles d'entrée sortie
        return self.__inout[self.__width:]

    @property
    def bottom(self) -> tuple[str,...]:
        return self.__inout[:self.__width]


    @classmethod
    def decode(cls, game_id:str) -> "Tracks":
        """
        game_id: chaîne selon jeu Tracks
        ex: 8x8:zl6a6b3m9f,2,S3,3,3,3,4,8,6,2,2,2,4,8,S6,2,6
        """
        sizeStr, contentStr = game_id.split(':')
        wStr, hStr = sizeStr.split('x')
        width:int = int(wStr)
        height:int = int(hStr)
        parts = contentStr.split(',')

        railsStr = parts[0].replace("A", "1").replace("C", "2")
        AB = []
        clues:list[int] = []
        for index, item in enumerate(parts[1:]):
            if item.startswith("S"):
                AB.append(index)
                item = item[1:].strip()
            if item == "":
                clues.append(-1)
            else:
                clues.append(int(item))
        assert len(clues) == width + height, "taille ne correspond pas aux indices"
        assert len(AB) == 2, "nombre de sorties incohérent"

        # il faut ensuite décoder les rails présents.
        railsBrut = decode_grid_clues(
            width,
            railsStr,
            show_zero_jump=False
        )
        rails = {(i,j):Tracks.TAGS[v] for (i,j),v in railsBrut.items()}
        return Tracks(width, height, rails, clues, AB)