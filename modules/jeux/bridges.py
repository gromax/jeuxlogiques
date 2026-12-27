from modules.tex.misc import list_to_showList
from modules.container.bridges import Bridges as Data
from modules.solvers.bridges import Solver
from modules.htmldecoder.bridges2 import decode_html
from modules.primitives.types import PAIRE
from typing import cast

from modules.jeux.game import AbstractGame

class Bridges(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex_items(self) -> list[str]:
        data = cast(Data, self.data)
        W = data.width
        H = data.height
        output = [
            "%\\begin{scope}[shift={(0.5,0.5)}]",
            f"%\\draw[line width=0.5pt] (0,0) grid[step=1] ({W-1},{H-1});",
            "%\\end{scope}"
        ]
        islands = data.islands

        # affichage des connexion possibles
        connexions = data.connexions
        str_connexions = ",".join(f"{i1}/{j1}/{i2}/{j2}" for i1,j1,i2,j2 in connexions)
        output += [
            f"\\begin{{scope}}[shift={{(0.5,{H - 0.5})}}, yscale=-1]",
            "\\foreach \\a/\\b/\\c/\\d in {" + str_connexions + "} {",
            "\\draw[line width=8pt, black!20!white] (\\b,\\a) -- (\\d,\\c);",
            "}",
            "\\end{scope}"
        ]

        solution:dict[PAIRE,int]|bool = self.solution
        if isinstance(solution, dict):
            list_str = ",".join([f"{index1//W}/{index1%W}/{index2//W}/{index2%W}/{v}" for (index1,index2),v in solution.items() if v > 0])
            output += [
                "\\ifthenelse{\\showCor = 1}{",
                f"\\begin{{scope}}[shift={{(0.5,{data.height - 0.5})}}, yscale=-1]",
                f"\\foreach \\a/\\b/\\c/\\d/\\v in {{{list_str}}} {{",
                "\\foreach \\k in {1, ..., \\v}{",
                "\\ifthenelse{\\a = \\c}{",
                "\\draw[line width=2pt, yshift= {(\\k - \\v/2 - 0.5)*4pt}] (\\b,\\a) -- (\\d,\\c);",
                "}{",
                "\\draw[line width=2pt, xshift= {(\\k - \\v/2 - 0.5)*4pt}] (\\b,\\a) -- (\\d,\\c);",
                "}",
                "} }",
                "\\end{scope}",
                "}{ }"
            ]
        output += list_to_showList(
            W,
            H,
            {(i,j):True for (i,j) in islands},
            symbol = lambda it:"B" if it else '',
            macroname = "showCircleList",
            size=0.6
        )
        output += list_to_showList(
            W,
            H,
            islands,
            macroname="showListBold",
            size=2
        )
        return output


