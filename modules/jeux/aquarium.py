from modules.htmldecoder.aquarium import decode_html
from modules.container.aquarium import Data
from modules.solvers.aquarium import Solver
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
        clues = self.__data.clues
        zones = self.__data.zones
        output = [
            "% aquarium",
            f"% {game_id}",
            "\\begin{tikzpicture}[scale=1]"
        ]
        strTop = "{" + ",".join(["" if c==-1 else str(c) for c in clues[:w]])+"}"
        strLeft = "{" + ",".join(["" if c==-1 else str(c) for c in clues[w:]])+"}"
        output.append("\\def\\bordsHBGD{"+strTop + ",{ },"+strLeft+",{ }}")
        output.append("\\sideItems{"+str(w)+"}{"+str(h)+"}{\\bordsHBGD}{1}")

        if isinstance(self.__sol, list):
            output += list_to_showList(
                w,
                h,
                self.__sol,
                cor = True,
                symbol = lambda item: "b" if item else " ",
                macroname = "showColorList",
            )

        output += [
            "\\begin{scope}[shift={(0," + str(h) + ")}, yscale=-1]",
            "\\draw[line width=.5pt] (0,0) grid[step=1] (" + str(w) + ", " + str(h) + ");"
        ]
        
        for z in zones:
            output.append(z.cadre().tex())
        output.append("\\end{scope}")

        
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
