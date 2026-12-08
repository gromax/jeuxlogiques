from modules.primitives.types import PAIRE
from modules.container.container import AbstractData
from modules.tathamdecoder.misc import code_grid_clues, decode_grid_clues

class Loopy(AbstractData):
    __clues:dict[PAIRE, int]

    def __init__(
            self,
            width:int,
            height:int,
            clues:dict[PAIRE, int]
        ):
        super().__init__(width,height)
        self.__clues = clues.copy()

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 7x7t0:a22d3c1b3022a3c3a2b02b2b1b31a1d2b
        cluesStr = code_grid_clues(self.width, self.height, self.__clues,show_zero_jump=False)
        return f"{self.width}x{self.height}t0:{cluesStr}"
    
    @property
    def clues(self) -> dict[PAIRE, int]:
        return self.__clues.copy()

    @classmethod
    def decode(cls, game_id:str) -> "Loopy":
        """
        game_id: chaîne selon jeu loopy de simon tatham
        exemple, uniquement pour les carrés : 7x7t0:a22d3c1b3022a3c3a2b02b2b1b31a1d2b
        """
        sizeStr, contentStr = game_id.split(':')
        wStr, hStr = sizeStr.split("x")
        width = int(wStr)
        assert hStr.endswith("t0"), "game_id incorrect"
        height = int(hStr[:-2]) # supprime le "t0"
        clues = decode_grid_clues(width, contentStr, show_zero_jump=False)
        return Loopy(width, height, clues)


