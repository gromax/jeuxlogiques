from modules.solvers.undead import Solver
from modules.container.undead import Undead as Data
from modules.tex.misc import sideItems, list_to_showList
from modules.htmldecoder.undead import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Undead(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex_items(self) -> list[str]:
        data = cast(Data, self.data)
        H = data.height
        W = data.width
        output = [
            f"\\undeadHeader{{{W}}}{{{data.ghosts}}}{{{data.vampires}}}{{{data.zombies}}}",
            f"\\draw[line width=1pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=0.2pt] (0,0) grid[step=1] ({W}, {H});"
        ]
        output += list_to_showList(
            W,
            H,
            data.mirrors,
            default = " ",
            symbol = lambda item: "L" if item is True else "R",
            macroname = "undead",
        )
        output += sideItems(
            W,
            H,
            data.top,
            data.right,
            data.bottom,
            data.left,
            size = 1.5
        )

        solution:list[str]|bool = self.solution
        if isinstance(solution, list):
            output += list_to_showList(
                W,
                H,
                solution,
                size = 1,
                cor = True
            )
        return output
