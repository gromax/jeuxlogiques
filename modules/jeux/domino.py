from modules.htmldecoder.domino import decode_html
from modules.container.domino import Data
from modules.solvers.domino import Solver
from modules.tex.misc import list_to_showList, indexes_to_command

class Game:
    __data:Data
    __sol:tuple[list[int],list[int]]|bool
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
        output = [
            "% domino",
            f"% {game_id}",
            "\\begin{tikzpicture}[scale=1]"
        ]

        if isinstance(self.__sol, tuple):
            down, right = self.__sol
            output += indexes_to_command(
                w,
                h,
                down,
                cor = True,
                commands = [
                    "//draw[fill=red!40!white] <coord> ++ (-.4,-.4) rectangle ++ (.8,1.8);"
                ]
            )
            output += indexes_to_command(
                w,
                h,
                right,
                cor = True,
                commands = [
                    "//draw[fill=red!40!white] <coord> ++ (-.4,-.4) rectangle ++ (1.8,.8);"
                ]
            )
        output += [
            "\\begin{scope}[shift={(0," + str(h) + ")}, yscale=-1]",
            "\\draw[line width=.5pt] (0,0) grid[step=1] (" + str(w) + ", " + str(h) + ");"
        ]

        output += list_to_showList(
            w,
            h,
            clues
        )
        
        
        
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)
