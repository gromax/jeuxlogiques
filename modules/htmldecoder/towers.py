from modules.container.towers import Towers
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-skyscrapers.com/"

DIMS = {
    "easy":3,
    "medium":4,
    "hard":5,
    "large":7
}

PATTERN_CLUE = r'<text text-anchor="middle" dy=".35em" x="([0-9]+(?:.[0-9]+)?)" y="([0-9]+(?:.[0-9]+)?)"[^>]*>([1-9])<\/text>'

def decode_html(dimension:str) -> Towers:
    assert dimension in DIMS, f"Difficulté/Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    
    size = 6 if dimension == "large" else 5
    knowns = {}
    
    clues_brut = misc.get_items(
        html,
        PATTERN_CLUE,
        lambda x, y, value: (int(float(x)//46)-1, int(float(y)//46)-1, int(value))
    )
    clues_org:dict[str,list[int]] = {
        "left":[0]*size,
        "right":[0]*size,
        "top":[0]*size,
        "bottom":[0]*size
    }
    for icol,iline,v in clues_brut:
        if 0 <= iline < size and 0 <= icol < size:
            #c'est une valeur donnée
            knowns[iline,icol] = v
        elif iline <0:
            clues_org["top"][icol] = v
        elif iline>=size:
            clues_org["bottom"][icol] = v
        elif icol <0:
            clues_org["left"][iline] = v
        else:
            clues_org["right"][iline] = v
    clues = sum((clues_org[side] for side in ('top', 'bottom', 'left', 'right')), [])
    return Towers(size, tuple(clues), knowns)
