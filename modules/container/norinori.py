# jeu norinori
# on a une grille avec des zones irrégulières
# il faut noircir des cases :
# - les cases noires vont toujours par paire, avec un bord commun, formant un domino
# - deux dominos ne peuvent avoir de bord commun
# - chaque région doit avoir 2 cases noircies
# - un domino peut être entièrement dans une région ou être à cheval sur une frontière

from modules.container.zonesgrid import ZonesGrid

Norinori = ZonesGrid
