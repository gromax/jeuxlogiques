from abc import ABC, abstractmethod
from typing import Callable
from modules.container.container import AbstractData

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
        assert set(options) <= {"scale"}
        scale = int(options.get("scale",1))
        output = [
            "% adjaccent",
            f"% {self.data.full_game_id}"
            f"\\begin{{tikzpicture}}[scale={scale}]"
        ]
        output += self.tex_items()
        output.append("\\end{tikzpicture}")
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
        assert set(options) <= {"url", "tatham"}, "options incorrectes"
        # pour l'instant seulement avec internet
        if self.DATA_CLASS is None:
            raise NotImplementedError("DATA_CLASS must be defined")
        if "url" in options:
            if self.HTML_METHOD is None:
                raise NotImplementedError("HTML_METHOD must be defined")
            self.__data = self.HTML_METHOD(options["url"])
            assert isinstance(self.__data, self.DATA_CLASS)
        elif "tatham" in options:
            if not issubclass(self.DATA_CLASS, AbstractData):
                raise ValueError("DATA_CLASS must inherit AbstractData")
            self.__data = self.DATA_CLASS.decode(options["tatham"])
        else:
            raise ValueError("Aucun paramètre valide")

    @property
    def data(self) -> AbstractData:
        return self.__data

    @classmethod
    def get_data_from_html(cls, commands)->AbstractData:
        if cls.HTML_METHOD is None:
            raise NotImplementedError(f"Le chargement html n'est pas implémentée pour {cls.__name__}")
        return cls.HTML_METHOD(commands)

