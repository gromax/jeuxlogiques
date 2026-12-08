from modules.container.techtonic import Techtonic as Data
from modules.solvers.techtonic import Solver
from modules.tex.misc import list_to_showList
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
            "% techtonic",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=1]",
            f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]",
            f"\\draw[line width=1pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]
        for z in data.zones:
            output.append(z.cadre().tex())
        output.append("\\end{scope}")

        clues = data.clues
        output += list_to_showList(
            W,
            H,
            clues
        )
        
        solution:list[int]|bool = self.solution
        if isinstance(solution, list):
            output += list_to_showList(
                W,
                H,
                solution,
                size = 1.2,
                cor = True,
                exclude = clues
            )

        output.append("\\end{tikzpicture}")
        return "%\n".join(output)


