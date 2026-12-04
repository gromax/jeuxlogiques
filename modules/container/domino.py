# jeu domino
# on a une grille et des numéros dans les cases.
# les items correspondent à des dominos
# on doit marquer les dominos, c'est dire associer les cases par paires
# de sorte qu'un domino ne se répète jamais

class Data:
    __width:int
    __height:int
    __clues:tuple[int,...]

    def __init__(
            self,
            width:int,
            height:int,
            clues:tuple[int,...]
        ):
        self.__width = width
        self.__height = height
        self.__clues = clues

    @property
    def width(self) -> int:
        return self.__width

    @property
    def height(self) -> int:
        return self.__height

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 9x9:1,2,3...
        return f"{self.__width}x{self.__height}:{','.join(str(c) for c in self.__clues)}"
    
    @property
    def clues(self) -> tuple[int,...]:
        return self.__clues

    @classmethod
    def decode(cls, game_id:str) -> "Data":
        """
        game_id: chaîne codant le jeu
        """
        sizeStr, contentStr = game_id.split(':')
        wStr, hStr = sizeStr.split("x")
        width = int(wStr)
        height = int(hStr)
        clues = [int(v) for v in contentStr.split(',')]
        return Data(width, height, tuple(clues))