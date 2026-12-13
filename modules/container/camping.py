import modules.tathamdecoder as tat
from modules.container.container import AbstractData

class Camping(AbstractData):
    __trees:tuple[int,...]
    __right:tuple[int,...]
    __top:tuple[int,...]

    def __init__(
            self,
            width:int,
            height:int,
            trees:list[int],
            right:list[int],
            top:list[int]
        ):
        super().__init__(width,height)
        self.__trees = tuple(trees)
        self.__right = tuple(right)
        self.__top = tuple(top)

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 15x15:bcaececfcgbebbdbac_cn_bra__bd__eqgefddaiab_ckb,2,4,2,4,2,4,3,4,3,2,4,1,4,3,3,4,3,3,3,4,2,4,3,3,3,2,2,2,2,5
        code_trees = tat.code_list_int(self.__trees, size=self.height*self.width)
        clues_str = tat.code_list_int(
            self.__top + self.__right,
            delta=False
        )
        return f"{self.width}x{self.height}:{code_trees},{clues_str}"
    
    @property
    def trees(self) -> tuple[int,...]:
        return self.__trees
    
    @property
    def top(self) -> tuple[int,...]:
        return self.__top
    
    @property
    def right(self) -> tuple[int,...]:
        return self.__right

    @classmethod
    def decode(cls, game_id:str) -> "Camping":
        """
        game_id: chaîne selon jeu tentss
        """
        width:int
        height:int
        trees:list[int]
        right:list[int]
        top:list[int]
        width, height, content_str = tat.get_with_height(game_id)
        parts = content_str.split(',')
        trees = tat.decode_list_int(parts[0], count_empty_spaces=True, size=height*width)
        clues_part = parts[1:]
        if len(clues_part) == 1:
            clues = tat.decode_list_int(
                clues_part[0],
                delta = False
            )
        else:
            clues = [int(car) for car in clues_part]
        top = clues[:width]
        right = clues[width:]
        return Camping(width, height, trees, right, top)