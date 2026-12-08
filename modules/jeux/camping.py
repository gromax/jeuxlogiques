from modules.container.camping import Camping as Data
from modules.solvers.camping import Solver
from modules.tex.misc import list_to_showList, sideItems
from typing import cast

from modules.jeux.game import AbstractGame

class Camping(AbstractGame):
    DATA_CLASS = Data
    SOLVER = Solver

    def tex(self) -> str:
        """
        Retourne le code LaTeX pour générer le jeu
        """
        data = cast(Data, self.data)
        W = data.width
        H = data.height
        output = [
            "% camping",
            f"% {data.game_id}"
        ]
        output.append("\\begin{tikzpicture}[scale=.7]")
        output.append(f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W}, {H});")

        output += list_to_showList(
            W,
            H,
            {(index//W,index%W):"B" for index in data.trees},
            size = 0.2,
            macroname = "showCircleList"
        )
        output += sideItems(
            W,
            H,
            data.top,
            data.right,
            [],
            [],
            size=1
        )

        solution:tuple[list[bool], list[int]]|bool = self.solution
        if isinstance(solution, tuple):
            tents, ownerships = solution
            output += self.__sol_tex(data, tents, ownerships)
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

    def __sol_tex(self, data:Data, tents:list[int], ownerships:list[int]) -> list[str]:
        W = self.data.width
        H = self.data.height
        output = [
            "\\ifthenelse{\\showCor = 1}{"
        ]
        output+= list_to_showList(
            W,
            H,
            tents,
            size = 1,
            symbol = lambda item: "T" if item else " "
        )
        # on va séparer les possessions horizontales des possessions verticales
        hor = []
        ver = []
        for (tree, tent) in zip(data.trees, ownerships):
            iTree = tree // W
            jTree = tree % W
            iTent = tent // W
            jTent = tent % W
            iRef = min(iTree, iTent)
            jRef = min(jTree, jTent)
            if iTree != iTent: # vertical
                ver.append(f"{iRef}/{jRef}")
            else:
                hor.append(f"{iRef}/{jRef}")
        horStr = ",".join(hor)
        verStr = ",".join(ver)
        output.append(f"\\begin{{scope}}[shift={{(0,{H})}}, yscale=-1]")
        if horStr != "":
            output.append(f"\\foreach \\y/\\x in {{{horStr}}} {{\\draw[line width=1.5pt] (\\x,\\y) rectangle ++ (2,1);}}" )
        if verStr != "":
            output.append(f"\\foreach \\y/\\x in {{{verStr}}} {{\\draw[line width=1.5pt] (\\x,\\y) rectangle ++ (1,2);}}" )
        output.append("\\end{scope}")
        output.append("}{ }")
        return output
