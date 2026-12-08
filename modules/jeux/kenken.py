from modules.container.kenken import Kenken as Data
from modules.solvers.kenken import Solver
from modules.tex.misc import list_to_showList
from typing import cast

from modules.jeux.game import AbstractGame

class Kenken(AbstractGame):
    DATA_CLASS = Data
    SOLVER = Solver

    def __operToTex(self, operName:str, operValue:int) -> str:
        if operName == 'd':
            op = "\\div"
        elif operName == "a":
            op = "+"
        elif operName == "s":
            op = "-"
        else:
            op = "\\times"
        light = f"{operValue}{op}"
        return f"$\\bm{{{light}}}$"

    def tex(self):
        data = cast(Data, self.data)
        W = data.width
        H = data.height
        output = [
            "% kenken",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=1]",
            f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]",
            f"\\draw[line width=.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]
        for z in data.zones:
            output.append(z.cadre().tex())
        for z, clue in zip(data.zones, data.clues):
            oper, value = clue
            opTex = self.__operToTex(oper, value)
            iline, icol = z.getFirstCellCoords()
            tagStr = f"\\draw ({icol},{iline}) node[below right, scale=0.8]{{ {opTex} }};"
            output.append(tagStr)
        output.append("\\end{scope}")

        solution:list[int]|bool = self.solution
        if isinstance(solution, list):
            output += list_to_showList(
                W,
                H,
                solution,
                size = 1.5,
                cor = True
            )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
