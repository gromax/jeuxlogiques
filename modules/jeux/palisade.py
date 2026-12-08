from modules.primitives.cellgroup import CellGroup
from modules.solvers.palisade import Solver
from modules.container.palisade import Palisade as Data
from modules.tex.misc import list_to_showList
from typing import cast

from modules.jeux.game import AbstractGame
class Palisade(AbstractGame):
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
            "% palisade",
            f"% {data.game_id}"
        ]
        output.append("\\begin{tikzpicture}[scale=.7]")
        output.append(f"\\draw[line width=0.5pt] (0,0) grid[step=1] ({W}, {H});")
        output += list_to_showList(
            W,
            H,
            data.clues,
            size = 1.5,
            default = " "
        )

        solution:list[int]|bool = self.solution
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
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

