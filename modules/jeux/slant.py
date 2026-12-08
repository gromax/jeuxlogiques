from modules.container.slant import Slant as Data
from modules.solvers.slant import Solver
from modules.tex.misc import list_to_showList
from modules.htmldecoder.slant import decode_html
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
            "% slant",
            f"% {data.game_id}",
            "\\medskip",
            "\n"
            "\\begin{tikzpicture}[scale=1]",
            f"\\draw[line width=1pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        solution:list[bool]|bool = self.solution
        if isinstance(solution, list):
            output += list_to_showList(
                W,
                H,
                solution,
                cor = True,
                macroname = "slant",
                symbol = lambda v: 'c' if v else 'd'
            )
        output += list_to_showList(
            W+1,
            H+1,
            data.clues,
            macroname = "islands",
            addDims = [0.3]
        )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

