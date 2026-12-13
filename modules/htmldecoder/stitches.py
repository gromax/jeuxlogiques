from modules.container.stitches import Stitches
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-stitches.com/"
PATTERN_CLUE = r'<text text-anchor="[^"]*" dy="\.35em" x="([0-9]+(?:\.[0-9]+)?)" y="([0-9]+(?:\.[0-9]+)?)"[^>]*class="pz-t pz-t-st-clue"[^>]*>([0-9]+)<\/text>'

DIMS = {
    "small1":0,
    "medium1":2,
    "medium2":4,
    "large1":7,
    "large2":8
}

SIZES = {
    "small1":5,
    "medium1":7,
    "medium2":7,
    "large1":10,
    "large2":10
}


def decode_html(dimension:str) -> Stitches:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    n = int(dimension[-1])
    size = SIZES[dimension]
    clues_brut = misc.get_items(
        html,
        PATTERN_CLUE,
        lambda xs,ys,v: (int(float(ys)-57)//31,int(float(xs)-57)//31, int(v))
    )
    clues_top = [-1]*size
    clues_left = [-1]*size
    for iline,icol,v in clues_brut:
        if iline < 0:
            clues_top[icol] = v
        else:
            clues_left[iline] = v
    z = misc.get_path(html,size,size,offset=41.5)
    return Stitches(z, clues_top + clues_left,n)


    
