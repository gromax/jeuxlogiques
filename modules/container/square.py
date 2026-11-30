from modules.primitives.types import PAIRE

class Data:
    """
    Contient les informations de jeu
    """
    __knowns:dict[PAIRE, int]
    __size:int

    def __init__(
        self,
        size:int,
        knowns:dict[PAIRE,int]
    ):
        self.__size = size
        self.__knowns = knowns

    @property
    def height(self) -> int:
        return self.__size
    
    @property
    def width(self) -> int:
        return self.__size

    @property
    def size(self) -> int:
        return self.__size

    @property
    def game_id(self) -> str:
        # Forme :
        # ex: 5:2k2l
        return f"{self.__size}:{self.__game_id_knowns()}"

    def __game_id_knowns(self) -> str:
        if len(self.__knowns) == 0:
            return ""
        ijs = sorted(self.__knowns)
        current_index = 0
        cars = []
        for (i,j) in ijs:
            index = i*self.__size + j
            while index > current_index:
                d = min(26, index - current_index)
                letter = chr(ord('a') + d - 1)
                current_index += d
                cars.append(letter)
            value = self.__knowns[i,j]
            cars.append(str(value))
            current_index += 1
        N = self.__size**2
        while current_index < N:
            d = min(26, N - current_index)
            letter = chr(ord('a') + d - 1)
            current_index += d
            cars.append(letter)
        return "," + "".join(cars)

    @property
    def knowns(self) -> dict[PAIRE, int]:
        return self.__knowns

    @classmethod
    def decode(cls, game_id:str) -> "Data":
        sizeStr, knownsStr = game_id.split(":")
        size = int(sizeStr)
        if knownsStr == "":
            return Data(size, {})
        knowns:dict[PAIRE,int] = {}
        current_index = 0
        for car in knownsStr:
            d = ord(car) - ord('a') + 1
            if 1 <= d <= 26:
                current_index += d
            elif car in "123456789":
                i = current_index//size
                j = current_index%size
                knowns[i,j] = int(car)
                current_index += 1
        return Data(size, knowns)


    
    
