from modules.primitives.types import PAIRE
from modules.container.container import AbstractData

class Galaxy(AbstractData):
    __stars:tuple[PAIRE,...]

    def __init__(
            self,
            width:int,
            height:int,
            stars:tuple[PAIRE, ...]|list[PAIRE]
        ):
        super().__init__(width,height)
        self.__stars = tuple(stars)

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 7x7:akisdznfrqtkh
        S = 2*self.width - 1
        # les coordonnées sont doublées pour conserver des entiers
        lastIndex = -1
        letters = []
        for (iline, icol) in self.__stars:
            index = iline*S + icol
            saut = index - lastIndex
            assert saut > 0, "étoiles trop proches"
            nzs = saut // 25-1 if saut%25==0 else saut//25
            iletter = saut - nzs*25
            letters.append("z"*nzs + chr(ord('a') + iletter - 1))
            lastIndex = index
        return f"{self.width}x{self.height}:{''.join(letters)}"

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "galaxies"
    
    @property
    def stars(self) -> tuple[PAIRE, ...]:
        return self.__stars
    
    @classmethod
    def decode(cls, game_id:str) -> "Galaxy":
        """
        game_id: chaîne selon jeu galaxy de simon tatham
        ex: 7x7:akisdznfrqtkh
        """
        sizeStr, contentStr = game_id.split(':')
        width, height = map(int, sizeStr.split("x"))

        values = [ord(letter) - ord('a') + 1 for letter in contentStr]
        t = -1
        S = 2*width - 1
        stars = [] # les coords sont doublées pour conserver des entiers
        for v in values:
            t += v
            if v == 26:
                # un z sert à faire un saut plus grand
                # exemple zc pour 28
                t -= 1
                continue
            stars.append((t//S, t%S))
        return Galaxy(width, height, stars)