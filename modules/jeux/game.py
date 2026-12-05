from abc import ABC, abstractmethod
from typing import Callable, Any
from modules.container.container import AbstractData

class AbstractGame(ABC):
    DATA_CLASS = None
    HTML_METHOD:Callable[[str],Any]|None = None
    SOLVER = None
    __data:AbstractData
    
    @property
    def game_id(self) -> str:
        """
        renvoie l'id du game
        """
        return self.__data.game_id

    @abstractmethod
    def tex(self) -> str:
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



