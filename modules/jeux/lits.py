from modules.htmldecoder.lits import decode_html
from modules.container.lits import Lits as Data
from modules.solvers.lits import Solver
from modules.primitives.types import PAIRE
from modules.tex.misc import list_to_showList
from typing import cast

from modules.jeux.game import AbstractGame

class Lits(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex_items(self) -> list[str]:
        data = cast(Data, self.data)
        H = data.height
        W = data.width
        zones = data.zones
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
            f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]",
            f"\\draw[line width=1pt] (0,0) grid[step=1] ({W}, {H});"
        ]
        for z in zones:
            output.append(z.cadre().tex())
        output.append("\\end{scope}")
        return output
