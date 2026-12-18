from abc import ABC, abstractmethod
from typing import Callable
from modules.container.container import AbstractData
from random import randrange
import os
PATH = "./grids/"

class AbstractGame(ABC):
    DATA_CLASS:type[AbstractData] | None = None
    HTML_METHOD:Callable[[str],AbstractData]|None = None
    SOLVER = None
    __data:AbstractData

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)

        if cls.DATA_CLASS is None:
            raise TypeError(
                f"{cls.__name__} must define DATA_CLASS"
            )

        if not issubclass(cls.DATA_CLASS, AbstractData):
            raise TypeError(
                f"{cls.__name__}.DATA_CLASS must inherit from AbstractData"
            )

    @property
    def game_id(self) -> str:
        """
        renvoie l'id du game
        """
        return self.__data.game_id

    def tex(self, **options) -> str:
        assert set(options) <= {"width", "title", "add_title", "level"}
        frame_width = float(options.get("width", 8))
        title = options.get("title", self.data.name_for_print)
        add_title = options.get("add_title", "")
        if add_title:
            title += " -- "+add_title
        width = frame_width-0.3
        level = options.get("level", "")
        if level:
            level = f"\\faGraduationCap {level}"
        output = [
            f"\\begin{{cadre}}{{{title}}}{{{frame_width}cm}}{{{level}}}",
            f"% {self.data.full_game_id}",
            f"\\resizebox{{{width}cm}}{{!}}{{",
            f"\\begin{{tikzpicture}}[]"
        ]
        output += self.tex_items()
        output+= [
            "\\end{tikzpicture}",
            "}",
            "\\end{cadre}"
        ]
        return "%\n".join(output)

    @abstractmethod
    def tex_items(self) -> list[str]:
        """
        renvoie le code tex
        """

    @property
    def solution(self):
        if self.SOLVER is None:
            return False
        if not callable(getattr(self.SOLVER, "solve", None)):
            return False
        solver = self.SOLVER(self.__data)
        return solver.solve()

    def __init__(self, **options):
        assert set(options) <= {"url", "tatham", "data", "file", "rank", "transpose"}, "options incorrectes"
        # pour l'instant seulement avec internet

        if self.DATA_CLASS is None:
            raise NotImplementedError("DATA_CLASS must be defined")
        if not issubclass(self.DATA_CLASS, AbstractData):
            raise ValueError("DATA_CLASS must inherit AbstractData")
        if "url" in options:
            if self.HTML_METHOD is None:
                raise NotImplementedError("HTML_METHOD must be defined")
            self.__data = self.HTML_METHOD(options["url"])
            assert isinstance(self.__data, self.DATA_CLASS)
        elif "tatham" in options:
            self.__data = self.DATA_CLASS.decode(options["tatham"])
        elif "data" in options:
            data = options.get("data")
            assert isinstance(data, self.DATA_CLASS)
            self.__data = data
        elif "file" in options:
            file = str(options.get("fil"))
            game_name = self.DATA_CLASS.__name__.lower()
            filename = f"{game_name}.{file}"
            self.__data = self.__class__.get_data_from_file(filename, options.get("rank", -1))
        else:
            raise ValueError("Aucun paramètre valide")
        transpose = bool(options.get("transpose", False))
        if transpose:
            self.__data = self.__data.transpose()

    @property
    def data(self) -> AbstractData:
        return self.__data

    @classmethod
    def get_data_from_html(cls, dimension:str)->AbstractData:
        if cls.HTML_METHOD is None:
            raise NotImplementedError(f"Le chargement html n'est pas implémentée pour {cls.__name__}")
        return cls.HTML_METHOD(dimension)

    @classmethod
    def get_data_from_file(cls, filename:str, rank:int=-1):
        if not filename.endswith(".txt"):
            filename += ".txt"
        assert os.path.exists(PATH + filename), f"{PATH}{filename} n'existe pas."
        assert isinstance(cls.DATA_CLASS, AbstractData)
        with open(PATH + filename, 'r', encoding='utf8') as f:
            lines = f.readlines()
        n = len(lines)
        if rank >= 0:
            rank = rank % n
        else:
            rank = randrange(n)
        game_id = lines[rank].strip()
        return cls.DATA_CLASS.decode(game_id)
        

