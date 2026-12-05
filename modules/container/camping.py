from modules.tathamdecoder.misc import code_list_int, decode_list_int

class Data:
    __width:int
    __height:int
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
        self.__width = width
        self.__height = height
        self.__trees = tuple(trees)
        self.__right = tuple(right)
        self.__top = tuple(top)

    @property
    def width(self) -> int:
        return self.__width

    @property
    def height(self) -> int:
        return self.__height

    @property
    def game_id(self) -> str:
        # construit un game_id version tatham
        # ex : 15x15:bcaececfcgbebbdbac_cn_bra__bd__eqgefddaiab_ckb,2,4,2,4,2,4,3,4,3,2,4,1,4,3,3,4,3,3,3,4,2,4,3,3,3,2,2,2,2,5
        cluesList = [str(clue) for clue in self.__top] + [str(clue) for clue in self.__right]
        code_trees = code_list_int(self.__trees, size=self.__height*self.__width)
        cluesList = "".join(str(clue) for clue in self.__top+self.__right)
        return f"{self.__width}x{self.height}:{code_trees},{cluesList}"
    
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
    def decode(cls, game_id:str) -> "Data":
        """
        game_id: chaîne selon jeu tentss
        """
        width:int
        height:int
        trees:list[int]
        right:list[int]
        top:list[int]

        sizeStr, contentStr = game_id.split(':')
        if "x" in sizeStr:
            wStr, hStr = sizeStr.split('x')
            width = int(wStr)
            height = int(hStr)
        else:
            width = int(sizeStr)
            height = width
        parts = contentStr.split(',')
        trees = decode_list_int(parts[0], count_empty_spaces=True)
        clues = [int(car) for car in parts[1:]]
        top = clues[:width]
        right = clues[width:]
        return Data(width, height, trees, right, top)