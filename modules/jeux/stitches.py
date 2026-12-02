from modules.htmldecoder.stitches import decode_html
from modules.container.stitches import Data
from modules.solvers.stitches import Solver
from modules.tex.misc import list_command_raw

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
        game_id = self.__data.game_id
        h = self.__data.height
        w = self.__data.width
        clues = self.__data.clues
        zones = self.__data.zones
        output = [
            "% stitches",
            f"% {game_id}",
            "\\begin{tikzpicture}[scale=1]"
        ]
        strTop = "{" + ",".join([str(c) for c in clues[:w]])+"}"
        strLeft = "{" + ",".join([str(c) for c in clues[w:]])+"}"
        output.append("\\def\\bordsHBGD{"+strTop + ",{ },"+strLeft+",{ }}")
        output.append("\\sideItems{"+str(w)+"}{"+str(h)+"}{\\bordsHBGD}{1}")

        output += [
            "\\begin{scope}[shift={(0," + str(h) + ")}, yscale=-1]",
            "\\draw[line width=.5pt] (0,0) grid[step=1] (" + str(w) + ", " + str(h) + ");"
        ]
        
        for z in zones:
            output.append(z.cadre().tex())
        output.append("\\end{scope}")

        if isinstance(self.__sol, list):
            output += list_command_raw(
                w,
                h,
                self.__sol,
                cor = True,
                varname = '\\a/\\b/\\c/\\d',
                symbol = lambda paire: f"{paire[0]%w}/{paire[0]//w}/{paire[1]%w}/{paire[1]//w}",
                commands = [
                    "\\draw[line width=4pt, red!50!black] (\\a,\\b) -- (\\c,\\d);"
                    "\\draw[line width=2pt, red!50!black, fill=white] (\\a,\\b) circle(.2) (\\c,\\d) circle(.2);"
                ]
            )
        
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
