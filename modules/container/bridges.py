from modules.primitives.types import PAIRE, DCLUES, MCLUES
import re
from modules.container.container import AbstractData
import modules.tathamdecoder as tat
from types import MappingProxyType

class Bridges(AbstractData):
    __islands:MCLUES
    __max_bridges:int
    __cons:tuple[tuple[int,int,int,int]]

    def __init__(
            self,
            width:int,
            height:int,
            islands:DCLUES,
            max_bridges:int
        ):
        super().__init__(width, height)
        self.__islands = MappingProxyType(islands.copy())
        self.__max_bridges = max_bridges
        self.__make_connexions()

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 7x7m2:a3d31h3c42b2a3b2e3a6b3b2d3
        islands = tat.code_grid_clues(
            self.width,
            self.height,
            self.__islands,
            show_zero_jump=False,
            extends="cumul"
        )
        return f"{self.width}x{self.height}m{self.__max_bridges}:{islands}"
    
    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "passerelles"
    
    @property
    def islands(self) -> MCLUES:
        return self.__islands

    @property
    def max_bridges(self) -> int:
        return self.__max_bridges
    
    def __make_connexions(self):
        """
        renvoie la liste des coordonnées connectées (i1,j1) -> (i2,j2)
        en un seul exemplaire
        """
        islands = self.__islands
        pos_per_lines = sorted(islands.keys()) 
        pos_per_columns = sorted(islands.keys(), key = lambda it:(it[1],it[0])) 

        cons = []
        for index,(i1,j1) in enumerate(pos_per_lines[:-1]):
            (i2,j2) = pos_per_lines[index+1]
            if i1 == i2:
                cons.append((i1,j1,i2,j2))
        for index,(i1,j1) in enumerate(pos_per_columns[:-1]):
            (i2,j2) = pos_per_columns[index+1]
            if j1 == j2:
                cons.append((i1,j1,i2,j2))
        self.__cons = tuple(cons)

    def neighborhood(self) -> dict[PAIRE,list[PAIRE]]:
        n = {key:[] for key in self.__islands}
        for i1,j1,i2,j2 in self.__cons:
            n[i1,j1].append((i2,j2))
            n[i2,j2].append((i1,j1))
        return n

    @property
    def connexions(self) -> tuple[tuple[int,int,int,int]]:
        return self.__cons
    
    @classmethod
    def decode(cls, game_id:str) -> "Bridges":
        """
        game_id: chaîne selon jeu loopy de simon tatham
        ex: 7x7m2:a3d31h3c42b2a3b2e3a6b3b2d3
        """
        pattern = r'^(?P<w>[1-9][0-9]*)x(?P<h>[1-9][0-9]*)m(?P<m>[1-4]):(?P<i>.*)$'
        res = re.match(pattern, game_id)
        if not res:
            raise ValueError(f"{game_id} est un code invalide pour Bridges")
        width = int(res["w"])
        height = int(res["h"])
        m = int(res["m"])
        islands = tat.decode_grid_clues(
            width,
            res["i"],
            show_zero_jump = False,
            extends="cumul"
        )
        return Bridges(width, height, islands, m)
