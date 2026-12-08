from modules.htmldecoder.star import decode_html
from modules.container.star import Star as Data
from modules.solvers.star import Solver
from modules.tex.misc import list_to_showList
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex(self):
        data = cast(Data,self.data)
        H = data.height
        W = data.width
        output = [
            "% star",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=1]"
        ]
        output += [
            f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]",
            f"\\draw[line width=.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]
        
        for z in data.zones:
            output.append(z.cadre().tex())
        output.append("\\end{scope}")

        solution:list[bool]|bool = self.solution
        if isinstance(solution, list):
            output += list_to_showList(
                W,
                H,
                solution,
                cor = True,
                macroname="showListSymbol",
                size = 1.5,
                symbol = lambda value: 'S' if value else ' '
            )
        
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
