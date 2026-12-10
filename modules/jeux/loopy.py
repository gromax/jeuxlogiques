from modules.primitives.cellgroup import CellGroup
from modules.solvers.loopy import Solver
from modules.container.loopy import Loopy as Data
from modules.tex.misc import list_to_showList
from modules.htmldecoder.loopy2 import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Loopy(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex_items(self) -> list[str]:
        """
        Retourne le code LaTeX pour générer le jeu
        """
        data = cast(Data, self.data)
        W = data.width
        H = data.height

        output = [
            f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W},{H});"
        ]

        output += list_to_showList(
            W,
            H,
            data.clues,
            size = 1.5,
            default = " "
        )

        solution:list[bool]|bool = self.solution
        if isinstance(solution, list):
            cells = CellGroup("interior")
            coords = [(index//W, index%W) for (index, value) in enumerate(solution) if value is True]
            cells.add_coords(coords)
            output.append("\\ifthenelse{\\showCor=1}{")
            output.append(f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]")
            output.append(cells.cadre().tex())
            output.append("\\end{scope}")
            output.append("}{ }")
        return output

