from modules.htmldecoder.domino import decode_html
from modules.container.domino import Domino as Data
from modules.solvers.domino import Solver
from modules.tex.misc import list_to_showList, indexes_to_command
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex(self):
        data = cast(Data, self.data)
        H = data.height
        W = data.width
        output = [
            "% domino",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=1]"
        ]

        sol:tuple[list[int],list[int]]|bool = self.solution
        if isinstance(sol, tuple):
            down, right = sol
            output += indexes_to_command(
                W,
                H,
                down,
                cor = True,
                commands = [
                    "//draw[fill=red!40!white] <coord> ++ (-.4,-.4) rectangle ++ (.8,1.8);"
                ]
            )
            output += indexes_to_command(
                W,
                H,
                right,
                cor = True,
                commands = [
                    "//draw[fill=red!40!white] <coord> ++ (-.4,-.4) rectangle ++ (1.8,.8);"
                ]
            )
        output += [
            f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]",
            f"\\draw[line width=.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        output += list_to_showList(
            W,
            H,
            data.clues
        )
        
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
