from modules.htmldecoder.stitches import decode_html
from modules.container.stitches import Stitches as Data
from modules.solvers.stitches import Solver
from modules.tex.misc import list_command_raw, sideItems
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
            "% stitches",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=1]"
        ]

        # valeurs sur les bords
        output += sideItems(
            W,
            H,
            data.top,
            [],
            [],
            data.left,
            size=1
        )
        output += [
            f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]",
            f"\\draw[line width=.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]
        
        for z in data.zones:
            output.append(z.cadre().tex())
        output.append("\\end{scope}")

        solution:list[tuple[int,int]]|bool = self.solution
        if isinstance(solution, list):
            output += list_command_raw(
                W,
                H,
                solution,
                cor = True,
                varname = '\\a/\\b/\\c/\\d',
                symbol = lambda paire: f"{paire[0]%W}/{paire[0]//W}/{paire[1]%W}/{paire[1]//W}",
                commands = [
                    "\\draw[line width=4pt, red!50!black] (\\a,\\b) -- (\\c,\\d);"
                    "\\draw[line width=2pt, red!50!black, fill=white] (\\a,\\b) circle(.2) (\\c,\\d) circle(.2);"
                ]
            )
        
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
