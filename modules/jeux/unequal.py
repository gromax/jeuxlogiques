from typing import Tuple
from modules.htmldecoder.unequal import decode_html
from modules.solvers.unequal import Solver
from modules.primitives.direction import Direction
from modules.container.unequal import Data, CONSTRAINT
from modules.tex.misc import list_to_showList

class Game:
    """
    Grille de jeu pour unequal
    """
    __data:Data
    __sol:list[int]|bool

    def __init__(self, **options):
        assert set(options) <= {"url", "tatham"}, "options incorrectes"
        # pour l'instant seulement avec internet
        if "url" in options:
            self.__data = decode_html(options["url"])
        elif "tatham" in options:
            self.__data = Data.decode(options["tatham"])
        else:
            raise ValueError("Aucun paramètre valide")
        solver = Solver(self.__data)
        self.__sol = solver.solve()

    @property
    def game_id(self) -> str:
        return self.__data.game_id

    def __ineq_symbol(self, constraint:CONSTRAINT) -> str:
        ((iline,icol),(iline2,icol2)) = constraint
        dline, dcol = (iline2-iline, icol2-icol)
        d = Direction.step_to_dir(dline, dcol)
        return f"{icol}/{iline}/{d.tex_angle()}"

    def __ineq_symbols(self) -> str:
        return ", ".join(self.__ineq_symbol(c) for c in self.__data.constraints)

    def tex(self) -> str:
        """
        Retourne le code LaTeX pour générer le jeu
        """
        knowns = self.__data.knowns
        S = self.__data.size
        output = [
            "% unequal",
            f"% {self.__data.game_id}"
        ]
        output.append("\\begin{tikzpicture}[scale=1.5]")
        output.append("\\inequalGrid{"+str(S)+"}")
        output.append("\\begin{scope}[shift={(0.5,"+str(S-0.5)+")}, yscale=-1]")
        output.append("  \\foreach \\x/\\y/\\r in {" + self.__ineq_symbols() + "} {")
        output.append("    \\begin{scope}[shift={(\\x,\\y)}, rotate=\\r] \\draw[line width=2pt] (.4,-.2) --++ (.2,.2) --++ (-.2,.2);\\end{scope}")
        output.append("  }")
        if len(knowns)>0:
            knowns = "{" + ", ".join([f"{icol}/{iline}/{k}" for (iline, icol), k in knowns.items()]) + "}"
            output.append("\\foreach \\x/\\y/\\k in "+knowns+" \\draw (\\x,\\y) node[scale=1.5]{\\k};")
        output.append("\\end{scope}")
        if isinstance(self.__sol, list):
            output += list_to_showList(S, S, self.__sol,
                size = 1.5,
                cor = True
            )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

