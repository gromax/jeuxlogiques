# jeu lits
# on a une grille avec des zones irrégulières
# il faut noircir des cases :
# - pour former un tetraminos LITS dans chaque zone,
# - deux tétraminos identiques ne peuvent avoir un bord commun,
# - l'ensemble des cases noircies soient connexes,
# - on ait jamais un bloc de 2x2 cases noircies.

from modules.container.zonesgrid import ZonesGrid

class Lits(ZonesGrid):
    @property
    def name_for_print(self) -> str:
        """
        renvoie un nom adapté pour l'impression
        """
        return "L.I.T.S"
