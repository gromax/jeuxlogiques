from modules.htmldecoder.yingyang import decode_html
from modules.container.yingyang import YingYang as Data
from modules.solvers.yingyang import Solver
from modules.tex.misc import list_to_showList
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def tex(self):
        data = cast(Data, self.data)
        H = data.height
        W = data.width
        output = [
            "% yingyang",
            f"% {data.game_id}",
            "\\begin{tikzpicture}[scale=1]",
            f"\\draw[line width=.5pt] (0,0) rectangle ({W}, {H});",
            f"\\draw[line width=.1pt] (0,0) grid[step=1] ({W}, {H});"
        ]

        solution:dict[tuple[int,int], bool]|bool = self.solution
        if isinstance(solution, dict):
            output.append("\\ifthenelse{\\showCor = 1}{")
            hconns, vconns = self.__con()
            output.append(f"\\connectListH{{{W}}}{{{H}}}{{ {{{",".join(hconns)}}} }}")
            output.append(f"\\connectListV{{{W}}}{{{H}}}{{ {{{",".join(vconns)}}} }}")
            output += list_to_showList(
                W,
                H,
                solution,
                cor = False,
                default = ' ',
                macroname = "showCircleList",
                symbol = lambda v: 'B' if v is True else 'N',
                addDims = [0.3]
            )
            output.append("}{ }")

        output += list_to_showList(
            W,
            H,
            data.clues,
            cor = False,
            default = ' ',
            macroname = "showCircleList",
            symbol = lambda v: 'B' if v is True else 'N',
            addDims = [0.4]
        )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

    def __con(self, solution:dict[tuple[int,int], bool]) -> tuple[list[str],list[str]]:
        hconns = []
        vconns = []
        h = self.data.height
        w = self.data.width
        for i in range(h):
            for j in range(w):
                c = 0
                if i<h-1 and solution[i+1,j] == solution[i,j]:
                    c += 1
                if i>0 and solution[i-1,j] == solution[i,j]:
                    c += 2
                vconns.append(str(c))
                c = 0
                if j<w-1 and solution[i,j+1] == solution[i,j]:
                    c += 1
                if j>0 and solution[i,j-1] == solution[i,j]:
                    c += 2
                hconns.append(str(c))
        return hconns, vconns
