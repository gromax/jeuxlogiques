from modules.container.slant import Data
from modules.solvers.slant import Solver
from modules.tex.misc import list_to_showList
from modules.htmldecoder.slant import decode_html

class Game:
    __data:Data
    __sol: list[bool]|bool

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

    def tex(self):
        output = [
            "% slant",
            f"% {self.__data.game_id}",
            "\\medskip",
            "\n"
            "\\begin{tikzpicture}[scale=1]",
            "\\draw[line width=1pt] (0,0) rectangle (" + str(self.__data.width) + ", " + str(self.__data.height) + ");",
            "\\draw[line width=0.5pt] (0,0) grid[step=1] (" + str(self.__data.width) + ", " + str(self.__data.height) + ");"
        ]

        if isinstance(self.__sol, list):
            output += list_to_showList(
                self.__data.width,
                self.__data.height,
                self.__sol,
                cor = True,
                macroname = "slant",
                symbol = lambda v: 'c' if v else 'd'
            )
        output += list_to_showList(
            self.__data.width+1,
            self.__data.height+1,
            self.__data.clues,
            macroname = "islands",
            addDims = [0.3]
        )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

