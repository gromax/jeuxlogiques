from modules.container.tracks import Tracks as Data
from modules.solvers.tracks import Solver
from modules.tex.misc import sideItems, list_command_raw
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    DATA_CLASS = Data
    SOLVER = Solver

    def tex(self) -> str:
        data = cast(Data, self.data)
        H = data.height
        W = data.width
        output = [
            "% tracks",
            f"% {data.game_id}"
        ]
        output.append("\\begin{tikzpicture}[scale=.7]")
        output.append(f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W}, {H});")

        # valeurs sur les bords
        output += sideItems(
            W,
            H,
            data.top,
            data.right,
            data.bottom,
            data.left,
            symbol = lambda item:str(item) if item != -1 else "",
            size=1
        )

        solution:list[tuple[int,int]]|bool = self.solution
        if isinstance(solution,list):
            path = " -- ".join(f"({j},{i})" for (i,j) in solution)
            output.append("\\ifthenelse{\\showCor = 1}{")
            output.append(f"\\begin{{scope}}[shift={{(0.5,{H-.5})}}, yscale=-1]")
            output.append(f"\\clip (-.5,-.5) rectangle ({W-.5}, {H-.5});")
            output.append(f"\\draw[line width=8pt, black!50] {path};")
            output.append("\\end{scope}")
            output.append("}{ }")

        # rails donnés
        def symb(pos,item):
            i,j = pos
            d1, d2 = item
            y,x = d1.delta()
            t,z = d2.delta()
            return f"{x/2+j}/{y/2+i}/{(z-x)/2}/{(t-y)/2}"
        output += list_command_raw(
            W,
            H,
            [symb(pos,item) for pos,item in data.rails.items()],
            varname = "\\x/\\y/\\z/\\t",
            commands = ["\\draw[line width=8pt, black] (\\x,\\y) -| ++(\\z,\\t);"]
        )

        output.append("\\end{tikzpicture}")
        return "%\n".join(output)