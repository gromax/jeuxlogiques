from modules.htmldecoder.aquarium import decode_html
from modules.container.aquarium import Aquarium as Data
from modules.solvers.aquarium import Solver
from modules.tex.misc import list_to_showList, sideItems
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex(self):
        data = cast(Data, self.data)
        H = self.__data.height
        W = self.__data.width
        output = [
            "% aquarium",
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

        solution = self.solution
        if isinstance(solution, list):
            output += list_to_showList(
                W,
                H,
                solution,
                cor = True,
                symbol = lambda item: "b" if item else " ",
                macroname = "showColorList",
            )

        output += [
            f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]",
            f"\\draw[line width=.5pt] (0,0) grid[step=1] ({W},{H});"
        ]
        
        for z in data.zones:
            output.append(z.cadre().tex())
        output.append("\\end{scope}")

        
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
