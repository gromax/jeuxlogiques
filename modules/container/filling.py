from modules.container.numbergrid import NumberGrid

# jeu filling
# on a une grille et des numéros dans les cases.
# . on doit former des groupes de cases
# . chaque case doit appartenir à un groupe connexe
# . un numéro présent dans une case indique la taille du groupe auquel cette case appartient
# . deux groupes de taille identique ne peuvent avoir un bord commun
# . un groupe ne contenant aucune case numérotée est possible

# la grille dans son principe est donc identique à une grille de Range
class Filling(NumberGrid):
    SHOW_ZERO_JUMP = False
    EXTENDS = "cumul"
    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "filling"
