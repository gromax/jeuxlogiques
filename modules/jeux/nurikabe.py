from modules.htmldecoder.nurikabe import decode_html
from modules.container.nurikabe import Nurikabe as Data
from modules.solvers.nurikabe import Solver
from modules.tex.misc import list_to_showList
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
            "% nurikabe",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=1]",
            f"\\draw[line width=1pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        # solution
        solution:list[bool]|bool = self.solution
        if isinstance(solution, list):
            output += list_to_showList(
                w,
                h,
                self.__sol,
                cor = True,
                macroname = "showColorList",
                symbol = lambda v: 'k' if v else ' '
            )

        # problème
        output += list_to_showList(
            W,
            H,
            data.clues,
            size = 1
        )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
