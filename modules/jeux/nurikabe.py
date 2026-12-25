from modules.htmldecoder.nurikabe import decode_html
from modules.container.nurikabe import Nurikabe as Data
from modules.solvers.nurikabe import Solver
from modules.tex.misc import list_to_showList
from typing import cast

from modules.jeux.game import AbstractGame

class Nurikabe(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex_items(self) -> list[str]:
        data = cast(Data, self.data)
        W = data.width
        H = data.height
        # grise les cases évidentes car pénible sinon
        output = list_to_showList(
            W,
            H,
            self.__already_shaded(),
            macroname = "showColorList",
            symbol = lambda v: 'k' if v else ' '
        )

        # solution
        solution:list[bool]|bool = self.solution
        if isinstance(solution, list):
            output += list_to_showList(
                W,
                H,
                solution,
                cor = True,
                macroname = "showColorList",
                symbol = lambda v: 'k' if v else ' '
            )

        output += [
            f"\\draw[line width=1pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=.5pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        # problème
        output += list_to_showList(
            W,
            H,
            data.clues,
            macroname = "showListBold", #grille souvent beaucoup réduite
            size = 1.5
        )
        return output

    def __already_shaded(self) -> list[bool]:
        """
        Dans les grandes grilles, il peut être pénible de griser toutes les cases voisinant
        les 1. On bien celles bordant deux digits.
        """
        DELTAS = [(-1,0),(1,0),(0,-1),(0,1)]
        to_shade:list[bool] = []
        data = cast(Data, self.data)
        W = data.width
        clues = data.clues
        N = W*self.data.height
        for index in range(N):
            iline = index//W
            icol = index%W
            if (iline,icol) in clues:
                to_shade.append(False)
                continue
            neighbors = [clues[iline+di, icol+dj] for di,dj in DELTAS if (iline+di,icol+dj) in clues]
            if 1 in neighbors:
                to_shade.append(True)
                continue
            to_shade.append(len(neighbors)>1)
        return to_shade

            
