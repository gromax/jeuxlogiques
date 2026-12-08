from modules.container.pearl import Pearl as Data
from modules.solvers.pearl import Solver
from modules.tex.misc import list_to_showList
from modules.htmldecoder.pearl import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex(self):
        data = cast(Data, self.data)
        W = data.width
        H = data.height
        output = [
            "% pearl",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=1]",
            f"\\draw[line width=.5pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=.1pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        # solution
        solution:list[tuple[int,int]]|bool = self.solution
        if isinstance(solution, list):
            path = " -- ".join(f"({j},{i})" for (i,j) in solution)
            output.append("\\ifthenelse{\\showCor = 1}{")
            output.append(f"\\begin{{scope}}[shift={{(0.5,{H})}}, yscale=-1]")
            output.append(f"\\draw[line width=2pt] {path} -- cycle;")
            output.append("\\end{scope}")
            output.append("}{ }")

        # problème
        output += list_to_showList(
            W,
            H,
            data.clues,
            cor = False,
            default = ' ',
            macroname = "showCircleList",
            symbol = lambda v: 'N' if v is True else 'B',
            addDims = [0.3]
        )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
