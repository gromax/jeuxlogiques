from modules.primitives.direction import Direction
from modules.solvers.adjacent import Solver
from modules.tex.misc import list_to_showList
from modules.container.adjacent import Adjacent as Data
from modules.htmldecoder.adjacent import decode_html
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    """
    Grille de jeu pour unequal
    """
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def __adj_symbols(self) -> list[str]:
        output = []
        # seulement les Right et Down (car en doublons)
        data = cast(Data, self.data)
        for (iline,icol,d) in data.constraints:
            if d == Direction.UP or d == Direction.LEFT:
                continue
            output.append(f"{icol}/{iline}/{d.tex_angle()}")
        return output

    def tex(self) -> str:
        """
        Retourne le code LaTeX pour générer le jeu
        """
        data = cast(Data, self.data)
        W = data.width
        H = data.height
        output = [
            "% adjaccent",
            f"% {data.game_id}"
        ]
        output.append("\\begin{tikzpicture}[scale=1.5]")
        output.append(f"\\inequalGrid{{ {max(H,W)} }}")
        output.append(f"\\begin{{scope}}[shift={{(0.5,{H-0.5})}}, yscale=-1]")

        adjSymbols = self.__adj_symbols()
        if len(adjSymbols)>0:
            output.append("  \\foreach \\x/\\y/\\r in {" + ", ".join(adjSymbols) + "} {")
            output.append("    \\begin{scope}[shift={(\\x,\\y)}, rotate=\\r] \\draw[line width=4pt, black!50!white] (.5,-.3) --++ (0,.6);\\end{scope}")
            output.append("  }")
        output.append("\\end{scope}")

        output += list_to_showList(W, H, data.knowns,
            size = 1.5
        )
        solution = self.solution
        if isinstance(solution, list):
            output += list_to_showList(W, H, solution,
                size = 1.5,
                cor = True
            )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

