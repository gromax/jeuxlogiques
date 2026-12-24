from modules.solvers.heyawake import Solver
from modules.tex.misc import list_to_showList
from modules.container.heyawake import Heyawake as Data
from modules.htmldecoder.heyawake import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Heyawake(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex_items(self) -> list[str]:
        data = cast(Data,self.data)
        H = data.height
        W = data.width
        zones = data.zones
        solution = self.solution
        output = []

        if isinstance(solution, list):
            output += list_to_showList(
                W,
                H,
                solution,
                cor = True,
                symbol = lambda item: 'k' if item else ' ',
                macroname = "showColorList"
            )

        output += [
            f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]",
            f"\\draw[line width=.5pt] (0,0) grid[step=1] ({W},{H});"
        ]
        
        for z in zones:
            output.append(z.cadre().tex())
        output.append("\\end{scope}")



        output += list_to_showList(
            W,
            H,
            data.doubled_clues(),
            size=1.5
        )

        return output

