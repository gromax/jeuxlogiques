from modules.container.numbergrid import NumberGrid

# jeu range
# on a une grille et des numéros dans les cases.
# . on doit noircir des cases,
# . deux cases noires ne peuvent se toucher par un bord
# . toutes les cases blanches doivent ête connexes
# . les indices indiquent le nombre de case blanche visible horizontalement et verticalement
#   depuis la case numérotée, y compris elle-même

class Range(NumberGrid):
    SHOW_ZERO_JUMP = True # dépend de la taille potentielle des clues
    EXTENDS = "cumul"

    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "distance"