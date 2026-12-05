from modules.container.pearl import Data
from modules.solvers.pearl import Solver
from modules.tex.misc import list_to_showList
from modules.htmldecoder.pearl import decode_html
class Game:
    __data:Data
    __sol:list[tuple[int,int]]|bool
    def __init__(self, **options):
        assert set(options) <= {"url", "tatham"}, "options incorrectes"
        # pour l'instant seulement avec url
        assert "url" in options or "tatham" in options, "option url ou tatham obligatoire"
        if "url" in options:
            self.__data = decode_html(options["url"])
        else:
            self.__data = Data.decode(options["tatham"])
        solver = Solver(self.__data)
        self.__sol = solver.solve()

    @property
    def game_id(self) -> str:
        return self.__data.game_id

    def tex(self):
        w = self.__data.width
        h = self.__data.height
        clues = self.__data.clues
        output = [
            "% pearl",
            f"% {self.__data.game_id}",
            "\\begin{tikzpicture}[scale=1]",
            "\\draw[line width=.5pt] (0,0) rectangle (" + str(w) + ", " + str(h) + ");",
            "\\draw[line width=.1pt] (0,0) grid[step=1] (" + str(w) + ", " + str(h) + ");"
        ]

        # solution
        if isinstance(self.__sol, list):
            path = " -- ".join(f"({j},{i})" for (i,j) in self.__sol) + " -- cycle;"
            output.append("\\ifthenelse{\\showCor = 1}{")
            output.append("\\begin{scope}[shift={(0.5,"+str(h-0.5)+")}, yscale=-1]")
            output.append("\\draw[line width=2pt] "+path)
            output.append("\\end{scope}")
            output.append("}{ }")

        # problème
        output += list_to_showList(
            w,
            h,
            clues,
            cor = False,
            default = ' ',
            macroname = "showCircleList",
            symbol = lambda v: 'N' if v is True else 'B',
            addDims = [0.3]
        )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
