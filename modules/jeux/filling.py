from modules.container.filling import Filling as Data
#from modules.solvers.range import Solver
from modules.tex.misc import list_to_showList
from modules.htmldecoder.filling2 import decode_html
from typing import cast
from modules.primitives.cellgroup import CellGroup

from modules.jeux.game import AbstractGame

class Filling(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = None #Solver

    def tex_items(self) -> list[str]:
        data = cast(Data,self.data)
        H = data.height
        W = data.width
        output = []
        solution:list[int]|bool = self.solution
        output += [
            f"\\draw[line width=1pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        output += list_to_showList(
            W,
            H,
            data.clues,
            size=1
        )

        if isinstance(solution,list):
            # tracer un cadre pour chaque zone
            NZ = self.__data.zoneSize
            output.append("\\ifthenelse{\\showCor=1}{")
            output.append(f"\\begin{scope}[shift={(0,{H})}, yscale=-1]")
            for iZone in range(1, NZ+1):
                cells = CellGroup(f"zone #{iZone}")
                coords = [(index//w, index%w) for (index, value) in enumerate(solution) if value == iZone]
                cells.add_coords(coords)
                output.append(cells.cadre().tex())
            output.append("\\end{scope}")
            output.append("}{ }")



        return output

