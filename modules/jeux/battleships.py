from modules.container.battleships import Battleships as Data, BattlePart
from modules.primitives.types import PAIRE
from modules.solvers.battleships import Solver
from modules.tex.misc import list_to_showList, sideItems
from modules.htmldecoder.battleships import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Battleships(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex_items(self) -> list[str]:
        """
        Retourne le code LaTeX pour générer le jeu
        """

        data = cast(Data, self.data)
        W = data.width
        H = data.height
        output = [
            f"\\draw[line width=1pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        output += sideItems(
            W,
            H,
            data.top,
            data.right,
            [],
            [],
            size=1.5
        )

        solution:dict[PAIRE,BattlePart]|bool = self.solution
        if isinstance(solution, dict):
            output += list_to_showList(
                W,
                H,
                solution,
                symbol = lambda item: str(item),
                cor=True,
                macroname = "battleships",
                addDims = ["red!50!black"]

            )

        output += list_to_showList(
            W,
            H,
            data.knowns,
            symbol = lambda item: str(item),
            macroname = "battleships",
            addDims = ["black"]
        )



        return output


