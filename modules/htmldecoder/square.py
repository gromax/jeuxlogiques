from modules.container.square import Square
from modules.htmldecoder.misc import get_html, get_items, get_item
URL = "https://fr.puzzle-square-jam.com/"
PATTERN_CLUE = r'<text text-anchor="middle" dy=".35em" x="([0-9]+(?:.[0-9]+)?)" y="([0-9]+(?:.[0-9]+)?)"[^>]*>([1-9]?)<\/text>'
PATTERN_SIZE = r'<div class="pz-overlay" style="position: absolute; left: 0px; top: 0px; pointer-events: none; width: ([0-9]+)px; height: ([0-9]+)px;"><\/div>'


DIMS = {
    "easy":2,
    "hard":3,
    "large":5,
    "xlargeandeasy":8
}

def decode_html(dimension:str) -> Square:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = get_html(url, "#game")
    width, height = get_item(
        html,
        PATTERN_SIZE,
        lambda w,h: (int(w)//30, int(h)//30)
    )
    assert width == height
    list_clues = get_items(
        html,
        PATTERN_CLUE,
        lambda x,y,v:(int(round(float(y)-23.5,0))//30,int(round(float(x)-23.5,0))//30,int(v))
    )
    clues = {(iline,icol):value for (iline,icol,value) in list_clues}
    return Square(width, width, clues)
