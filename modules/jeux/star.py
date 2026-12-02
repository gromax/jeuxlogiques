from modules.htmldecoder.star import decode_html
from modules.container.star import Data
from modules.solvers.star import Solver
from modules.tex.misc import list_to_showList

class Game:
    __data:Data
    __sol:list[bool]|bool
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
        game_id = self.__data.game_id
        h = self.__data.height
        w = self.__data.width
        zones = self.__data.zones
        output = [
            "% star",
            f"% {game_id}",
            "\\begin{tikzpicture}[scale=1]"
        ]
        output += [
            "\\begin{scope}[shift={(0," + str(h) + ")}, yscale=-1]",
            "\\draw[line width=.5pt] (0,0) grid[step=1] (" + str(w) + ", " + str(h) + ");"
        ]
        
        for z in zones:
            output.append(z.cadre().tex())
        output.append("\\end{scope}")

        if isinstance(self.__sol, list):
            output += list_to_showList(
                w,
                h,
                self.__sol,
                cor = True,
                macroname="showListSymbol",
                size = 1.5,
                symbol = lambda value: 'S' if value else ' '
            )
        
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
