from modules.htmldecoder.unequal import decode_html
from modules.solvers.unequal import Solver
from modules.primitives.direction import Direction
from modules.container.unequal import Unequal as Data, CONSTRAINT
from modules.tex.misc import list_to_showList
from typing import cast

from modules.jeux.game import AbstractGame

class Game(AbstractGame):
    DATA_CLASS = Data
    HTML_METHOD = staticmethod(decode_html)
    SOLVER = Solver

    def __ineq_symbol(self, constraint:CONSTRAINT) -> str:
        ((iline,icol),(iline2,icol2)) = constraint
        dline, dcol = (iline2-iline, icol2-icol)
        d = Direction.step_to_dir(dline, dcol)
        return f"{icol}/{iline}/{d.tex_angle()}"

    def __ineq_symbols(self, data:Data) -> str:
        return ", ".join(self.__ineq_symbol(c) for c in data.constraints)

    def tex(self) -> str:
        data = cast(Data, self.data)
        H = data.height
        W = data.width
        output = [
            "% unequal",
            f"% {data.game_id}"
        ]
        output.append("\\begin{tikzpicture}[scale=1.5]")
        output.append(f"\\inequalGrid{{{max(H,W)}}}")
        output.append(f"\\begin{{scope}}[shift={{(0.5,{H-.5})}}, yscale=-1]")
        output.append(f"  \\foreach \\x/\\y/\\r in {{{self.__ineq_symbols(data)}}} {{")
        output.append("    \\begin{scope}[shift={(\\x,\\y)}, rotate=\\r] \\draw[line width=2pt] (.4,-.2) --++ (.2,.2) --++ (-.2,.2);\\end{scope}")
        output.append("  }")

        knownsStr = ", ".join([f"{icol}/{iline}/{k}" for (iline, icol), k in data.knowns.items()])
        if len(knownsStr)>0:
            output.append(f"\\foreach \\x/\\y/\\k in {{{knownsStr}}} \\draw (\\x,\\y) node[scale=1.5]{{\\k}};")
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

