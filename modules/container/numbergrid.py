from modules.container.container import AbstractData
import modules.tathamdecoder as tat
from modules.primitives.types import DCLUES, MCLUES
from types import MappingProxyType
from typing import Self

class NumberGrid(AbstractData):
    __clues:MCLUES
    SHOW_ZERO_JUMP = True # dépend de la taille potentielle des clues
    EXTENDS = "cumul"

    def __init__(
            self,
            width:int,
            height:int,
            clues:DCLUES
        ):
        super().__init__(width,height)
        self.__clues = MappingProxyType(clues.copy())

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 9x6:a3b3_7_5q9a3_9a11q10_5_8b5a
        code = tat.code_grid_clues(
            self.width,
            self.height,
            self.__clues,
            extends = self.EXTENDS,
            show_zero_jump = self.SHOW_ZERO_JUMP
        )
        return f"{self.width}x{self.height}:{code}"

    @property
    def clues(self) -> MCLUES:
        return self.__clues

    @classmethod
    def decode(cls, game_id:str) -> Self:
        """
        game_id: chaîne selon jeu palisade de simon tatham
        exemple, uniquement pour les carrés : 9x6:a3b3_7_5q9a3_9a11q10_5_8b5a
        """
        width, height, contentStr = tat.get_with_height(game_id)
        clues = tat.decode_grid_clues(
            width,
            contentStr,
            extends = cls.EXTENDS,
            show_zero_jump = cls.SHOW_ZERO_JUMP
        )
        return cls(width, height, clues)

    def transpose(self) -> Self:
        """
        Crée une copie transposée
        """
        clues = {(icol,iline):self.__clues[iline,icol] for (iline,icol) in self.__clues}
        return type(self)(self.height, self.width, clues)