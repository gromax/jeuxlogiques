from modules.primitives.direction import Direction
from modules.solvers.adjacent import Solver
from modules.tex.misc import list_to_showList
from modules.container.adjacent import Data
from modules.htmldecoder.adjacent import decode_html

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

    def __adj_symbols(self) -> list[str]:
        output = []
        # seulement les Right et Down (car en doublons)
        for (iline,icol,d) in self.__data.constraints:
            if d == Direction.UP or d == Direction.LEFT:
                continue
            output.append(f"{icol}/{iline}/{d.tex_angle()}")
        return output

    def tex(self) -> str:
        """
        Retourne le code LaTeX pour générer le jeu
        """
        S = self.__data.size
        output = [
            "% adjaccent",
            f"% {self.__data.game_id}"
        ]
        output.append("\\begin{tikzpicture}[scale=1.5]")
        output.append("\\inequalGrid{"+str(S)+"}")
        output.append("\\begin{scope}[shift={(0.5,"+str(S-0.5)+")}, yscale=-1]")

        adjSymbols = self.__adj_symbols()
        if len(adjSymbols)>0:
            output.append("  \\foreach \\x/\\y/\\r in {" + ", ".join(adjSymbols) + "} {")
            output.append("    \\begin{scope}[shift={(\\x,\\y)}, rotate=\\r] \\draw[line width=4pt, black!50!white] (.5,-.3) --++ (0,.6);\\end{scope}")
            output.append("  }")
        output.append("\\end{scope}")

        output += list_to_showList(S, S, self.__data.knowns,
            size = 1.5
        )
        if not isinstance(self.__sol, bool):
            output += list_to_showList(S, S, self.__sol,
                size = 1.5,
                cor = True
            )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

