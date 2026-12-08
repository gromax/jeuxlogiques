from modules.container.towers import Towers as Data
from modules.solvers.towers import Solver
from modules.tex.misc import list_to_showList, sideItems
from modules.htmldecoder.towers import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex(self) -> str:
        data = cast(Data, self.data)
        H = data.height
        W = data.width

        output = [
            "% towers",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=1.2]",
            f"\\draw[line width=1pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W}, {H});",
        ]
        output += sideItems(
            W,
            H,
            data.top,
            data.right,
            data.bottom,
            data.left,
            size = 1.5,
            symbol = lambda item: str(item) if item > 0 else ""
        )
        output += list_to_showList(
            W,
            H,
            data.knowns,
            size = 1.5
        )

        solution:list[int]|bool = self.solution
        if isinstance(solution, list):
            output += list_to_showList(
                W,
                H,
                solution,
                size = 1.2,
                cor = True,
                exclude = data.knowns
            )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)




