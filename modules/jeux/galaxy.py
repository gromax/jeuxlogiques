from modules.primitives.cellgroup import CellGroup
from modules.solvers.galaxy import Solver
from modules.container.galaxy import Galaxy as Data
from modules.htmldecoder.galaxy import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver
    
    def __groups(self, solution:list[int]):
        groups = {}
        for index, k in enumerate(solution):
            iline = index//self.data.width
            icol = index%self.data.width
            g:CellGroup = groups.get(k, CellGroup(f"G{k}"))
            g.add_coord(iline,icol)
            if k not in groups:
                groups[k] = g
        return groups

    def tex(self) -> str:
        data = cast(Data, self.data)
        W = self.data.width
        H = self.data.height

        stars = ",".join(f"{icol/2+.5}/{iline/2+.5}" for iline,icol in data.stars)
        output = [
            "% galaxy",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=.7]",
            f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W},{H});",
            f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]",
            f"\\foreach \\x/\\y in {{{ stars }}} {{",
            "  \\draw[fill=white] (\\x,\\y) circle(0.3);",
            "}"
        ]

        solution:list[int]|bool = self.solution
        if isinstance(solution, list):
            output.append("\\ifthenelse{\\showCor = 1}{")
            for g in self.__groups().values():
                output.append(g.cadre().tex())
            output.append("}{ }")
        output.append("\\end{scope}")
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

