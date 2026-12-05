# fonctions utilitaires pour codage / décodage façon tatham
import re

def code_grid_clues(width:int, height:int, clues:dict[tuple[int,int],int]) -> str:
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

def decode_grid_clues(width:int, code:str) -> dict[tuple[int,int],int]:
    """
    width: largeur de la grille
    code: chaîne comme a3b3_7_5q9a3_9a11q10_5_8b5a où
      une lettre indique un nombre de cases à sauter
      un _ indique qu'on n'en saute pas
      plusieurs lettres avec z si trop grand (zb pour 28)
      un nombre est l'indice chiffré
    renvoie le dictionnaire {(iline,icol):clue}
    """
    clues:dict[tuple[int,int],int] = {}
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

def int_to_letter(value:int, z_extends:bool)->str:
    """
    renvoie une lettre selon la valeur
    z_extends sert à étendre une valeur > 25
    0-> _
    1-> a
    25-> y
    26 ->za si z_extends, sinon z
    50 -> zy si z_extends, sinon erreur
    51 -> zza
    """
    if value == 0:
        return "_"
    assert value<=26 or z_extends
    if not z_extends:
        return chr(ord('a') + value-1)
    nzs = value//25-1 if value%25==0 else value//25
    return "z"*nzs + chr(ord('a') + value-nzs*25-1)

def letter_to_int(letter:str, z_extends:bool)->int:
    """
    renvoie un entier selon une lettre
    z_extends sert à étendre une valeur > 25
    _-> 0
    a-> 1
    y-> 25
    z -> 26 uniquement si not z_extends
    za ->26 uniquement si z_extends
    zy -> 50 uniquement si z_extends
    zza -> 51 uniquement si z_extends 
    """
    if letter == "_":
        return 0
    assert len(letter)==1 or z_extends
    if len(letter) == 1:
        assert not(letter == "z" and z_extends), "z sert à étendre, ne peut être seul"
        value = ord(letter)-ord('a')+1
        assert 1 <= value <= 26
        return value
    n = len(letter)
    assert letter[:-1] == (n-1)*"z"
    last = ord(letter[-1])-ord('a')+1
    assert 1 <= last <= 25
    return (n-1)*25+last

def code_list_int(L:tuple[int,...]|list[int], **options) -> str:
    """
    L: liste d'indice indiquant la case ou se trouve un item
    options:
        count_empty_spaces: indique si une lettre le nombre de places vide avant le suitant
                           sinon la lettre code l'écart avec le suivant
                           par défaut True
        size: indique la taille de la grille. Nécessaire si on veut compléter
        z_extends: indique que le caractère z sert à étendre au delà de 25
    renvoie un code type tatham
    exemples:
        [2,6,12,13] -> bce_ si count_empty_spaces == True
                    -> cdfa si count_empty_spaces == False
        [0,5,7]     -> _da  si count_empty_spaces == True
                    -> aeb  si count empty_spaces == False
                    -> aebc si count empty_spaces == False et size=10
    """
    assert set(options)<= {"count_empty_spaces", "size", "z_extends"}
    size = int(options.get("size", -1))
    count_empty_spaces = int(options.get("count_empty_spaces", True))
    z_extends = bool(options.get("z_extends", True))
    indices = [-1] + list(L) + [size] if size > max(L)+1 else [-1] + list(L)
    deltas = [indices[i]-indices[i-1] - count_empty_spaces for i in range(1,len(indices))]
    return "".join(int_to_letter(d, z_extends) for d in deltas)

def decode_list_int(code:str, **options)->list[int]:
    """
    code: un code façon tatham comme cdea
    options:
        count_empty_spaces: indique si une lettre le nombre de places vide avant le suitant
                            sinon la lettre code l'écart avec le suivant
                            par défaut True
        size: indique la taille de la grille. Nécessaire si on veut compléter
        z_extends: indique que le caractère z sert à étendre au delà de 25
    renvoie la liste d'indice
    exemples:
        bce_ -> [2,6,12,13] si count_empty_spaces == True
        cdfa                si count_empty_spaces == False
        _da  -> [0,5,7]     si count_empty_spaces == True
        aebc ->             si count empty_spaces == False et size = 10
        aebc -> [0,5,7,10]  si count empty_spaces == False
    """
    assert set(options)<= {"count_empty_spaces", "size", "z_extends"}
    z_extends = bool(options.get("z_extends", True))
    count_empty_spaces = int(options.get("count_empty_spaces", True))
    if code == "":
        return []
    if not z_extends:
        intervalles = [letter_to_int(letter, False)+count_empty_spaces for letter in code]
    else:
        assert re.match("^((z*[a-y])|_)*$", code)
        intervalles = [
            letter_to_int(c,True)+count_empty_spaces
            for c in re.findall("(?:z*[a-y])|_", code)
        ]
    out = [-1+intervalles[0]]
    for delta in intervalles[1:]:
        out.append(out[-1]+delta)
    size = options.get("size",max(out)+1)
    if out[-1]>= size:
        out.pop()
    return out

    


