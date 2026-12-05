from abc import ABC, abstractmethod

class AbstractData(ABC):
    """
    Contient les informations de jeu
    """

    @property
    @abstractmethod
    def height(self) -> int:
        """
        hauteur de la grille
        """

    @property
    @abstractmethod
    def width(self) -> int:
        """
        largeur de la grille
        """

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