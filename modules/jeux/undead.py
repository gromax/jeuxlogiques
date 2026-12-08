from modules.solvers.undead import Solver
from modules.container.undead import Undead as Data
from modules.tex.misc import sideItems, list_to_showList
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    DATA_CLASS = Data
    SOLVER = Solver

    def tex(self):
        data = cast(Data, self.data)
        H = data.height
        W = data.width
        output = [
            "% undead",
            f"% {data.game_id}",
            f"{{\\Large G = {data.ghosts} \\quad V = {data.vampires} \\quad Z = {data.zombies} }}",
            "\\medskip",
            "\n",
            "\\begin{tikzpicture}[scale=1]",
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
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
