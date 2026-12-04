# fonctions utilitaires pour codage / décodage façon tatham
from modules.primitives.types import PAIRE
import re

def code_grid_clues(width:int, height:int, clues:dict[PAIRE,int]) -> str:
    """
    width: largeur de la grille
    height: hauteur de la grille
    clues: liste des indices chiffrées (iline,icol):indice
    renvoie une chaîne comme a3b3_7_5q9a3_9a11q10_5_8b5a où
      une lettre indique un nombre de cases à sauter
      un _ indique qu'on n'en saute pas
      plusieurs lettres avec z si trop grand (zb pour 28)
      un nombre est l'indice chiffré
    """
    currentIndex = -1
    keys = sorted(clues.keys())
    symbols:list[str] = []
    for iline, icol in keys:
        index = iline*width + icol
        saut = index - currentIndex - 1
        currentIndex = index
        clue_str = str(clues[iline,icol])
        if currentIndex == 0:
            # pas de symbole de saut dans ce cas particulier
            symbols.append(clue_str)
            continue
        if saut == 0:
            symbols.append(f"_{clue_str}")
        else:
            symbols.append("z"*(saut//26) + chr(ord('a')+saut%26-1) + clue_str)
    # on ajoute un dernier saut pour les éventuels cases manquantes
    saut = width*height - currentIndex - 1
    if saut > 0:
        symbols.append("z"*(saut//26) + chr(ord('a')+saut%26-1))
    return "".join(symbols)

def decode_grid_clues(width:int, code:str) -> dict[PAIRE,int]:
    """
    width: largeur de la grille
    code: chaîne comme a3b3_7_5q9a3_9a11q10_5_8b5a où
      une lettre indique un nombre de cases à sauter
      un _ indique qu'on n'en saute pas
      plusieurs lettres avec z si trop grand (zb pour 28)
      un nombre est l'indice chiffré
    renvoie le dictionnaire {(iline,icol):clue}
    """
    clues:dict[PAIRE,int] = {}
    currentIndex = -1
    if code == "":
        return clues
    if '0'<= code[0] <= '9':
        code = '_'+code
    pattern = r'([_a-z]+)([0-9]+)'
    for (saut_str, clue_str) in re.findall(pattern, code):
        saut = 0
        for car in saut_str:
            if car =="_":
                saut += 0
            else:
                saut += ord(car) - ord('a') + 1
        clue = int(clue_str)
        currentIndex += saut + 1
        iline = currentIndex//width
        icol = currentIndex%width
        clues[iline,icol] = clue
    return clues
