from modules.container.numbergrid import NumberGrid

class Square(NumberGrid):
    SHOW_ZERO_JUMP = False
    EXTENDS = "cumul"

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "carré"

