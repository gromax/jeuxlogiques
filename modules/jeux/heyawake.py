from modules.solvers.heyawake import Solver
from modules.tex.misc import list_to_showList
from modules.container.heyawake import Data
from modules.htmldecoder.heyawake import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    """
    Grille de jeu pour unequal
    """
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex(self) -> str:
        """
        Retourne le code LaTeX pour générer le jeu
        """
        data = cast(Data,self.data)
        H = data.height
        W = data.width
        clues = data.clues
        zones = data.zones
        output = [
            "% heyawake",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=1]"
        ]

        output += [
            f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]",
            f"\\draw[line width=.5pt] (0,0) grid[step=1] ({W},{H});"
        ]
        
        for z in zones:
            output.append(z.cadre().tex())
        output.append("\\end{scope}")

        sol = self.solution
        if isinstance(sol, list):
            output += list_to_showList(
                W,
                H,
                sol,
                cor = True,
                symbol = lambda item: 'k' if item else ' ',
                macroname = "showColorList"
            )

        output += list_to_showList(
            W,
            H,
            clues
        )

        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

