from modules.container.tracks import Tracks as Data, RAIL_CLUES, Symbol
from modules.solvers.tracks import Solver
from modules.tex.misc import sideItems, list_command_raw
from modules.htmldecoder.tracks import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Tracks(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex_items(self) -> list[str]:
        data = cast(Data, self.data)
        H = data.height
        W = data.width
        output = []

        solution:list[tuple[int,int]]|bool = self.solution
        if isinstance(solution,list):
            path = " -- ".join(f"({j},{i})" for (i,j) in solution)
            output.append("\\ifthenelse{\\showCor = 1}{")
            output.append(f"\\begin{{scope}}[shift={{(0.5,{H-.5})}}, yscale=-1]")
            output.append(f"\\clip (-.5,-.5) rectangle ({W-.5}, {H-.5});")
            output.append(f"\\draw[line width=8pt, black!50, rounded corners=10pt] {path};")
            output.append("\\end{scope}")
            output.append("}{ }")

        output += [
            f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        # valeurs sur les bords
        output += sideItems(
            W,
            H,
            data.top,
            data.right,
            data.bottom,
            data.left,
            symbol = lambda item:str(item) if item != -1 else "",
            size=1.5
        )

        # rails donnés
        # cas des rails coudés
        def symb(pos:tuple[int,int],item:Symbol):
            i,j = pos
            d1, d2 = item
            y,x = d1.delta()
            t,z = d2.delta()
            return f"{x/2+j}/{y/2+i}/{(z-x)/2}/{(t-y)/2}"

        output += list_command_raw(
            W,
            H,
            [symb(pos,item) for pos,item in data.curved_rails().items() ],
            varname = "\\x/\\y/\\z/\\t",
            commands = ["\\draw[line width=8pt, black, rounded corners=10pt] (\\x,\\y) -| ++(\\z,\\t);"]
        )

        output += list_command_raw(
            W,
            H,
            [symb(pos,item) for pos,item in data.straight_rails().items() ],
            varname = "\\x/\\y/\\z/\\t",
            commands = ["\\draw[line width=8pt, black, rounded corners=10pt] (\\x,\\y) -- ++(\\z,\\t);"]
        )

        return output