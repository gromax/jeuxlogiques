from abc import ABC, abstractmethod

class AbstractData(ABC):
    """
    Contient les informations de jeu
    """
    __width:int
    __height:int

    def __init__(self, width:int, height:int):
        self.__width = width
        self.__height = height

    @property
    def name(self) -> str:
        """
        renvoie le nom du jeu
        """
        return self.__class__.__name__.lower()

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return self.name

    @property
    def height(self) -> int:
        """
        hauteur de la grille
        """
        return self.__height

    @property
    def width(self) -> int:
        """
        largeur de la grille
        """
        return self.__width

    @property
    def full_game_id(self) -> str:
        return f"{self.name}>{self.game_id}"

    @property
    @abstractmethod
    def game_id(self) -> str:
        """
        identifiant du jeu
        """

    @classmethod
    @abstractmethod
    def decode(cls, game_id:str) -> "AbstractData":
        """
        game_id: chaîne selon jeu loopy de simon tatham
        """