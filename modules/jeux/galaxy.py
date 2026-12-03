from modules.primitives.cellgroup import CellGroup
from modules.solvers.galaxy import Solver
from modules.container.galaxy import Data
from modules.htmldecoder.galaxy import decode_html

class Game:
    __data:Data
    __sol:list[int]|bool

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


    def __groups(self):
        assert isinstance(self.__sol, list)
        groups = {}
        for index, k in enumerate(self.__sol):
            iline = index//self.__data.width
            icol = index%self.__data.width
            g:CellGroup = groups.get(k, CellGroup(f"G{k}"))
            g.add_coord(iline,icol)
            if k not in groups:
                groups[k] = g
        return groups

    def tex(self) -> str:
        """
        Retourne le code LaTeX pour générer le jeu
        """
        w = self.__data.width
        h = self.__data.height
        output = [
            "% galaxy",
            f"% {self.__data.game_id}",
            "\\begin{tikzpicture}[scale=.7]",
            "\\draw[line width=0.5pt] (0,0) grid[step=1] ("+str(w)+","+str(h)+");",
            "\\begin{scope}[shift={(0,"+str(h)+")}, yscale=-1]",
            "\\foreach \\x/\\y in {"+",".join(f"{icol/2+.5}/{iline/2+.5}" for iline,icol in self.__data.stars)+"} {",
            "  \\draw[fill=white] (\\x,\\y) circle(0.3);",
            "}"
        ]
        if self.__sol is not False:
            output.append("\\ifthenelse{\\showCor = 1}{")
            for g in self.__groups().values():
                output.append(g.cadre().tex())
            output.append("}{ }")
        output.append("\\end{scope}")
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)

