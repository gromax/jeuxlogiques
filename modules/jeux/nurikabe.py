from modules.htmldecoder.nurikabe import decode_html
from modules.container.nurikabe import Nurikabe as Data
from modules.solvers.nurikabe import Solver
from modules.tex.misc import list_to_showList
from typing import cast

from modules.jeux.game import AbstractGame

class Nurikabe(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex_items(self) -> list[str]:
        data = cast(Data, self.data)
        W = data.width
        H = data.height
        # solution
        output = []
        solution:list[bool]|bool = self.solution
        if isinstance(solution, list):
            output += list_to_showList(
                W,
                H,
                solution,
                cor = True,
                macroname = "showColorList",
                symbol = lambda v: 'k' if v else ' '
            )

        output += [
            f"\\draw[line width=1pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        # problème
        output += list_to_showList(
            W,
            H,
            data.clues,
            macroname = "showListBold", #grille souvent beaucoup réduite
            size = 1.5
        )
        return output
