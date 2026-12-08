from modules.container.square import Square as Data
from modules.solvers.square import Solver
from modules.tex.misc import list_to_showList, list_command_raw
from modules.htmldecoder.square import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex(self) -> str:
        data = cast(Data,self.data)
        H = data.height
        W = data.width

        output = [
            "% square",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=1.2]",
            f"\\draw[line width=1pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W}, {H});",
        ]
        output += list_to_showList(
            W,
            H,
            data.knowns,
            size = 1.5
        )

        solution:list[tuple[int,int,int]]|bool = self.solution
        if isinstance(solution, list):
            output += list_command_raw(
                W,
                H,
                solution,
                cor = True,
                symbol = lambda item:f"{item[1]}/{item[0]}/{item[2]}",
                varname = "\\x/\\y/\\s",
                xshift = 0,
                yshift = 0,
                commands = [
                    "\\draw[line width=3pt, red!50!black] (\\x,\\y) rectangle++ (\\s,\\s);"
                ]
            )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)




