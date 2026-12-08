
from modules.primitives.types import PAIRE
from modules.tathamdecoder.misc import code_grid_clues, decode_grid_clues, decode_list_int, code_list_int
from modules.container.container import AbstractData

class Undead(AbstractData):
    __clues:tuple[int, ...]
    __ghosts:int
    __vampires:int
    __zombies:int
    __mirrors:dict[PAIRE, bool]

    def __init__(
        self,
        width:int,
        height:int,
        clues:list[int],
        ghosts:int,
        vampires:int,
        zombies:int,
        mirrors:dict[PAIRE, bool],
    ):
        """
        :param width: largeur du jeu
        :param height: hauteur du jeu
        :param clues: indices du bord donné dans le sens horaire depuis haut gauche
        :param ghosts: nombre de fantômes
        :param vampires: nombre de vampires
        :param zombies: nombre de zombies
        :param mirrors: dictionnaire des miroirs, clé = (i,j), valeur = True si miroir L, False sinon
        """
        super().__init__(width, height)
        self.__clues = tuple(clues)
        self.__ghosts = ghosts
        self.__vampires = vampires
        self.__zombies = zombies
        self.__mirrors = mirrors.copy()

    @property
    def game_id(self) -> str:
        # Forme : sizexsize:mirrors,laterals Clues
        mirrors10 = {(i,j):int(v) for (i,j),v in self.__mirrors.items()}
        mirrorsStr = code_grid_clues(
            self.width,
            self.height,
            mirrors10,
            show_zero_jump = False
        )
        latStr = code_list_int(
            self.__clues,
            delta=False
        )
        return f"{self.width}x{self.height}:{self.__ghosts},{self.__vampires},{self.__zombies},{mirrorsStr},{latStr}"

    @property
    def top(self) -> tuple[int, ...]:
        return self.__clues[:self.width]

    @property
    def right(self) -> tuple[int, ...]:
        return self.__clues[self.width:self.width + self.height]

    @property
    def bottom(self) -> tuple[int, ...]:
        return self.__clues[self.width + self.height:2 * self.width + self.height][::-1]

    @property
    def left(self) -> tuple[int, ...]:
        return self.__clues[2 * self.width + self.height:][::-1]

    @property
    def mirrors(self) -> dict[PAIRE, bool]:
        return self.__mirrors.copy()

    @property
    def ghosts(self) -> int:
        return self.__ghosts

    @property
    def vampires(self) -> int:
        return self.__vampires

    @property
    def zombies(self) -> int:
        return self.__zombies

    @classmethod
    def decode(cls, game_id:str) -> "Undead":
        """
        game_id: chaîne selon jeu keen de simon tatham
        """
        sizeStr, contentStr = game_id.split(':')
        wStr, hStr = sizeStr.split('x')
        width = int(wStr)
        height = int(hStr)

        items = contentStr.split(',')
        # 3 premiers items : nombre de ghosts, vampire, zombies
        ghosts = int(items[0])
        vampires = int(items[1])
        zombies = int(items[2])

        mirrorsStr = items[3].replace('L','1').replace('R','0')
        mirrorsBrut = decode_grid_clues(
            width,
            mirrorsStr,
            show_zero_jump=False
        )
        mirrors = {(i,j):bool(v) for (i,j),v in mirrorsBrut.items()}
        if len(items)>5:
            latCounts = list(map(int, items[4:]))
        else:
            latCounts = decode_list_int(
                items[4],
                delta=False
            )
        return Undead(width, height, latCounts, ghosts, vampires, zombies, mirrors)
