from modules.container.square import Data
from modules.solvers.square import Solver
from modules.tex.misc import list_to_showList, list_command_raw
from modules.htmldecoder.square import decode_html
from modules.primitives.types import PAIRE

class Game:
    __data:Data
    __sol:list[tuple[int,int,int]]|bool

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

    def tex(self) -> str:
        """
        Retourne le code LaTeX pour générer le jeu
        """
        S = self.__data.size

        output = [
            "% square",
            f"% {self.__data.game_id}",
            "\\begin{tikzpicture}[scale=1.2]",
            "\\draw[line width=1pt] (0,0) rectangle (" + str(S) + "," + str(S) +");",
            "\\draw[line width=0.5pt] (0,0) grid[step=1] (" + str(S) + "," + str(S) + ");",
        ]
        output += list_to_showList(
            S,
            S,
            self.__data.knowns,
            size = 1.5
        )

        if not isinstance(self.__sol, bool):
            output += list_command_raw(
                S,
                S,
                self.__sol,
                cor = True,
                symbol = lambda item:f"{item[1]}/{item[0]}/{item[2]}",
                varname = "\\x/\\y/\\s",
                xshift = 0,
                yshift = 0,
                commands = [
                    "\\draw[line width=3pt, red!50!black] (\\x,\\y) rectangle++ (\\s,\\s);"
                ]
            )
        output.append("\\end{tikzpicture}")
        return "%\n".join(output)




