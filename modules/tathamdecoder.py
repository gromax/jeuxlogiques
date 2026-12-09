# fonctions utilitaires pour codage / décodage façon tatham
from collections.abc import Mapping
import re

PAIRE = tuple[int,int]
CLUES = dict[PAIRE,int]
MCLUES = Mapping[PAIRE,int]

def code_grid_clues(width:int, height:int, clues:CLUES|MCLUES, **options) -> str:
    """
    width: largeur de la grille
    height: hauteur de la grille
    clues: liste des indices chiffrées (iline,icol):indice
    renvoie une chaîne comme a3b3_7_5q9a3_9a11q10_5_8b5a où
      une lettre indique un nombre de cases à sauter
      un _ indique qu'on n'en saute pas
      plusieurs lettres avec z si trop grand (zb pour 28)
      un nombre est l'indice chiffré
    options:
      extends: indique le mode d'extension.
        - "no", dans ce cas, un caractère vaut un nombre et on peut aller de 0 à 52 en prenant les majuscules
        - "z", dans ce cas le caractère 'z' vaut pour une extension de 25, par ex zza = 51
        - "cumul", les lettres se cumulent, par ex zab = 26+1+2
      count_empty_spaces: indique si une lettre le nombre de places vide avant le suitant
        sinon la lettre code l'écart avec le suivant
        par défaut True
      show_zero_jump: si un décalage de zéro, faut-il mettre _ ?
        inutile dans les cas où les clues ne font qu'un caractère
      fill: indique s'il faut remplir par un saut final
    """
    assert set(options) <= {"extends", "count_empty_spaces", "show_zero_jump", "fill"}
    opt_extends = options.get("extends", "z")
    assert opt_extends in ("no", "z", "cumul")
    count_empty_spaces = int(options.get("count_empty_spaces", True))
    fill = bool(options.get("fill", True))
    show_zero_jump = bool(options.get("show_zero_jump", True))
    car_zero = "_" if show_zero_jump else ""
    currentIndex = -1
    keys = sorted(clues.keys())
    symbols:list[str] = []
    for iline, icol in keys:
        index = iline*width + icol
        saut = index - currentIndex - count_empty_spaces
        currentIndex = index
        clue_str = str(clues[iline,icol])
        if currentIndex == 0:
            # pas de symbole de saut dans ce cas particulier
            symbols.append(clue_str)
            continue
        if saut == 0:
            symbols.append(f"{car_zero}{clue_str}")
        else:
            symbols.append(int_to_letter(saut, extends=opt_extends) + clue_str)
    # on ajoute un dernier saut pour les éventuels cases manquantes
    saut = width*height - currentIndex - count_empty_spaces
    if saut > 0 and fill:
        symbols.append(int_to_letter(saut, extends=opt_extends))
    return "".join(symbols)

def decode_grid_clues(width:int, code:str, **options) -> CLUES:
    """
    width: largeur de la grille
    code: chaîne comme a3b3_7_5q9a3_9a11q10_5_8b5a où
      une lettre indique un nombre de cases à sauter
      un _ indique qu'on n'en saute pas
      plusieurs lettres avec z si trop grand (zb pour 28)
      un nombre est l'indice chiffré
    options:
      extends: indique le mode d'extension.
        - "no", dans ce cas, un caractère vaut un nombre et on peut aller de 0 à 52 en prenant les majuscules
        - "z", dans ce cas le caractère 'z' vaut pour une extension de 25, par ex zza = 51
        - "cumul", les lettres se cumulent, par ex zab = 26+1+2
      count_empty_spaces: indique si une lettre le nombre de places vide avant le suitant
        sinon la lettre code l'écart avec le suivant
        par défaut True
      show_zero_jump: si un décalage de zéro, faut-il mettre _ ?
        inutile dans les cas où les clues ne font qu'un caractère
    renvoie le dictionnaire {(iline,icol):clue}
    """
    if code == "":
        return {}
    assert set(options) <= {"extends", "count_empty_spaces", "show_zero_jump"}
    opt_extends = options.get("extends", "z")
    assert opt_extends in ("no", "z", "cumul")
    count_empty_spaces = int(options.get("count_empty_spaces", True))
    show_zero_jump = bool(options.get("show_zero_jump", True))
    clues:dict[tuple[int,int],int] = {}
    currentIndex = -1
    if '0'<= code[0] <= '9':
        code = '_'+code
    if not show_zero_jump:
        # insérer des _ entre les chiffres
        code = re.sub(r'(?<=\d)(?=\d)', '_', code)
    pattern = r'([_a-z]+)([0-9]+)'
    for (saut_str, clue_str) in re.findall(pattern, code):
        saut = letter_to_int(saut_str, extends=opt_extends)
        clue = int(clue_str)
        currentIndex += saut + count_empty_spaces
        iline = currentIndex//width
        icol = currentIndex%width
        clues[iline,icol] = clue
    return clues

def int_to_letter(value:int, **options)->str:
    """
    renvoie une lettre selon la valeur
    options
      extends: indique le mode d'extension.
        - "no", dans ce cas, un caractère vaut un nombre et on peut aller de 0 à 52 en prenant les majuscules
        - "z", dans ce cas le caractère 'z' vaut pour une extension de 25, par ex zza = 51
        - "cumul", les lettres se cumulent, par ex zab = 26+1+2
    exemples:
        0-> _
        1-> a
        25-> y
        26 ->za si z_extends, sinon z
        50 -> zy si z_extends, sinon erreur
        51 -> zza
    """
    assert value >= 0
    if value == 0:
        return "_"
    if value == -1:
        return '?'
    assert set(options) <= {"extends"}
    opt_extends = options.get("extends", "z")
    assert opt_extends in ("no", "z", "cumul")
    cumulative = opt_extends == "cumul"
    z_extends = opt_extends == "z"
    assert value<=52 or z_extends or cumulative
    if cumulative:
        unit = "" if value%26 == 0 else chr(ord('a') + value%26-1)
        return "z"*(value//26)+ unit
    if not z_extends:
        return chr(ord('a') + value-1) if value <= 26 else chr(ord('A') + value-27)
    nzs = value//25-1 if value%25==0 else value//25
    return "z"*nzs + chr(ord('a') + value-nzs*25-1)

def letter_to_int(letters:str, **options)->int:
    """
    renvoie un entier selon une lettre
    options
      extends: indique le mode d'extension.
      - "no", dans ce cas, un caractère vaut un nombre et on peut aller de 0 à 52 en prenant les majuscules
      - "z", dans ce cas le caractère 'z' vaut pour une extension de 25, par ex zza = 51
      - "cumul", les lettres se cumulent, par ex zab = 26+1+2
    _-> 0
    a-> 1
    y-> 25
    z -> 26 uniquement si not z_extends
    za ->26 uniquement si z_extends
    zy -> 50 uniquement si z_extends
    zza -> 51 uniquement si z_extends
    B -> 28 uniquement si not z_extends
    """
    assert set(options) <= {"extends"}
    opt_extends = options.get("extends", "z")
    assert opt_extends in ("no", "z", "cumul")
    cumulative = opt_extends == "cumul"
    z_extends = opt_extends == "z"
    cumulative = bool(options.get("cumulative", False))
    assert not(z_extends and cumulative), "cumulative et z_extends ne peuvent être True en même temps"
    if letters == "_":
        return 0
    if letters == "?":
        return -1
    assert len(letters)==1 or z_extends
    if len(letters) == 1:
        assert not(letters == "z" and z_extends), "z sert à étendre, ne peut être seul"
        if 'A' <= letters <= 'Z' and not z_extends:
            value = ord(letters)-ord('A')+ 27
        elif 'a' <= letters <= 'z':
            value = ord(letters)-ord('a')+1
        else:
            raise ValueError(f"lettre {letters} invalide")
        return value
    if cumulative:
        return sum(ord(car)-ord('a')+1 for car in letters)
    n = len(letters)
    assert letters[:-1] == (n-1)*"z"
    last = ord(letters[-1])-ord('a')+1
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
        delta: indique si on compte les écarts ou la valeur absolue. Par défaut True
        group: indique que des lettres semblables peuvent être groupées quand il y en a plus de 2
               exemple a5 pour aaaaa
    renvoie un code type tatham
    exemples:
        [2,6,12,13] -> bce_ si count_empty_spaces == True
                    -> cdfa si count_empty_spaces == False
        [0,5,7]     -> _da  si count_empty_spaces == True
                    -> aeb  si count empty_spaces == False
                    -> aebc si count empty_spaces == False et size=10
    """
    assert set(options)<= {"count_empty_spaces", "size", "z_extends", "delta", "group"}
    size = int(options.get("size", -1))
    delta = bool(options.get("delta",True))
    count_empty_spaces = int(options.get("count_empty_spaces", True) and delta)
    z_extends = bool(options.get("z_extends", True))
    opt_extends = "z" if z_extends else "no"
    group = bool(options.get("group", False))
    if not delta:
        return "".join(int_to_letter(i, extends=opt_extends) for i in L)
    indices = [-1] + list(L) + [size] if size > max(L)+1 else [-1] + list(L)
    deltas = [indices[i]-indices[i-1] - count_empty_spaces for i in range(1,len(indices))]
    out = "".join(int_to_letter(d, extends=opt_extends) for d in deltas)
    if not group:
        return out
    return re.sub(
        r"(.)\1{2,}",
        lambda m: f"{m.group(1)}{len(m.group(0))}",
        out
    )

def decode_list_int(code:str, **options)->list[int]:
    """
    code: un code façon tatham comme cdea
    si des chiffres sont présents, ils sont toujours compris comme un regroupement
    par ex: a4 pour aaaa
    options:
        count_empty_spaces: indique si une lettre le nombre de places vide avant le suitant
                            sinon la lettre code l'écart avec le suivant
                            par défaut True
        size: indique la taille de la grille. Nécessaire si on veut compléter
        z_extends: indique que le caractère z sert à étendre au delà de 25
        delta: indique si on compte les écarts ou la valeur absolue. Par défaut True
    renvoie la liste d'indice
    exemples:
        bce_ -> [2,6,12,13] si count_empty_spaces == True
        cdfa                si count_empty_spaces == False
        _da  -> [0,5,7]     si count_empty_spaces == True
        aebc ->             si count empty_spaces == False et size = 10
        aebc -> [0,5,7,10]  si count empty_spaces == False
    """
    assert set(options)<= {"count_empty_spaces", "size", "z_extends", "delta"}
    z_extends = bool(options.get("z_extends", True))
    delta = bool(options.get("delta",True))
    count_empty_spaces = int(options.get("count_empty_spaces", True) and delta)
    if code == "":
        return []
    code =  re.sub( # remplacement des groupes
        r"([a-zA-Z_?])((?:\d+))",
        lambda m: m.group(1) * int(m.group(2)),
        code
    )
    if not z_extends:
        intervalles = [letter_to_int(letter, extends="no")+count_empty_spaces for letter in code]
    else:
        assert re.match("^((z*[a-y])|[_?])*$", code)
        intervalles = [
            letter_to_int(c,extends="z")+count_empty_spaces
            for c in re.findall("(?:z*[a-y])|[_?]", code)
        ]
    if not delta:
        return intervalles
    out = [-1+intervalles[0]]
    for delta in intervalles[1:]:
        out.append(out[-1]+delta)
    size = options.get("size",max(out)+1)
    if out[-1]>= size:
        out.pop()
    return out

def get_with_height(tatham_id) -> tuple[int,int,str]:
    sizeStr, contentStr = tatham_id.split(':')
    if 'x' in sizeStr:
        wStr, hStr = sizeStr.split("x")
        width = int(wStr)
        height = int(hStr)
    else:
        wStr = int(sizeStr)
        width = int(wStr)
        height = width
    return width, height, contentStr


