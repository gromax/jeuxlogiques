import re
from modules.primitives.direction import Direction
from modules.primitives.types import TuPAIRES as THERMO
from modules.container.container import AbstractData
import modules.tathamdecoder as tat

class Thermometres(AbstractData):
    __thermometres:tuple[tuple[tuple[int,int],...],...]
    __clues:tuple[int,...]

    def __init__(
            self,
            width:int,
            height:int,
            thermometres:tuple[THERMO,...],
            clues:list[int],
        ):
        super().__init__(width,height)
        self.__thermometres = thermometres
        self.__clues = tuple(clues)

    @property
    def game_id(self) -> str:
        thermos_str_list = []
        for t in self.__thermometres:
            iStart, jStart = t[0]
            thermos_str_list.append(f"{iStart*self.width+jStart}>{Direction.path_to_str(t)}")
        thermo_str = "".join(thermos_str_list)
        clues_str = tat.code_list_int(
            self.__clues,
            delta=False
        )
        return f"{self.width}x{self.height}:{thermo_str};{clues_str}"

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "thermomètres"
    
    @property
    def thermometres(self) -> tuple[THERMO,...]:
        return self.__thermometres
    
    @property
    def top(self) -> tuple[int,...]:
        return self.__clues[:self.width]
    
    @property
    def right(self) -> tuple[int,...]:
        return self.__clues[self.width:]

    @classmethod
    def decode(cls, game_id:str) -> "Thermometres":
        width, height, content_str = tat.get_with_height(game_id)
        thermos_str, clues_str = content_str.split(';')

        pattern = r'([0-9]*)>((?:[UDLR][a-z]*)+)'
        brut_content = [(int(start), path) for start, path in re.findall(pattern, thermos_str)]
        thermos:list[THERMO] = []
        for start, path in brut_content:
            i, j = start//width, start%width
            didjs = Direction.str_to_path(path)
            t = [(i,j)]
            for di, dj in didjs:
                dir = Direction.step_to_dir(di,dj)
                diStep, djStep = dir.delta()
                for _ in range(abs(di)+abs(dj)):
                    i += diStep
                    j += djStep
                    t.append((i,j))
            thermos.append(tuple(t))

        clues = tat.decode_list_int(
            clues_str,
            delta=False
        )
        return Thermometres(width, height, tuple(thermos), clues)