from modules.htmldecoder.yingyang import decode_html
from modules.container.yingyang import Data
from modules.solvers.yingyang import Solver
from modules.tex.misc import list_to_showList

class Game:
    __data:Data
    __sol:dict[tuple[int,int], bool]|bool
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
        game_id = self.__data.game_id
        clues = self.__data.clues
        output = [
            "% yingyang",
            f"% {game_id}",
            "\\begin{tikzpicture}[scale=1]",
            "\\draw[line width=.5pt] (0,0) rectangle (" + str(w) + ", " + str(h) + ");",
            "\\draw[line width=.1pt] (0,0) grid[step=1] (" + str(w) + ", " + str(h) + ");"
        ]

        # solution
        if isinstance(self.__sol, dict):
            output.append("\\ifthenelse{\\showCor = 1}{")
            hconns, vconns = self.__con()
            output.append("\\connectListH{"+str(w)+"}{"+str(h)+"}{ {"+",".join(hconns)+"} }")
            output.append("\\connectListV{"+str(w)+"}{"+str(h)+"}{ {"+",".join(vconns)+"} }")
            output += list_to_showList(
                w,
                h,
                self.__sol,
                cor = False,
                default = ' ',
                macroname = "showCircleList",
                symbol = lambda v: 'B' if v is True else 'N',
                addDims = [0.3]
            )
            output.append("}{ }")

        # problème
        output += list_to_showList(
            w,
            h,
            clues,
            cor = False,
            default = ' ',
            macroname = "showCircleList",
            symbol = lambda v: 'B' if v is True else 'N',
            addDims = [0.4]
        )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

    def __con(self) -> tuple[list[str],list[str]]:
        if not isinstance(self.__sol, dict):
            return [], []
        hconns = []
        vconns = []
        h = self.__data.height
        w = self.__data.width
        for i in range(h):
            for j in range(w):
                c = 0
                if i<h-1 and self.__sol[i+1,j] == self.__sol[i,j]:
                    c += 1
                if i>0 and self.__sol[i-1,j] == self.__sol[i,j]:
                    c += 2
                vconns.append(str(c))
                c = 0
                if j<w-1 and self.__sol[i,j+1] == self.__sol[i,j]:
                    c += 1
                if j>0 and self.__sol[i,j-1] == self.__sol[i,j]:
                    c += 2
                hconns.append(str(c))
        return hconns, vconns
