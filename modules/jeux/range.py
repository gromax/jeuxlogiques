from modules.container.range import Range as Data
from modules.solvers.range import Solver
from modules.tex.misc import list_to_showList
from modules.htmldecoder.range2 import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Range(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex_items(self) -> list[str]:
        data = cast(Data,self.data)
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
                symbol = lambda v: 'k' if v else ' '
            )

        output += [
            f"\\draw[line width=1pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        output += list_to_showList(
            W,
            H,
            data.clues,
            size=1.5
        )
        return output

