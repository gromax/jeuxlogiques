from modules.container.hitori import Hitori as Data
from modules.solvers.hitori import Solver
from modules.tex.misc import list_to_showList
from modules.htmldecoder.hitori2 import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Hitori(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex_items(self) -> list[str]:
        data = cast(Data, self.data)
        H = data.height
        W = data.width
        output = []
        solution:list[bool]|bool = self.solution
        if isinstance(solution, list):
            output += list_to_showList(
                W,
                H,
                solution,
                cor = True,
                macroname = "showColorList",
                symbol = lambda v: 'k' if v else ' ',
            )

        output += [
            f"\\draw[line width=1pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        output += list_to_showList(
            W,
            H,
            data.clues,
            size=1
        )
        return output

