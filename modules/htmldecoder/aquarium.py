from modules.container.aquarium import Aquarium
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-aquarium.com/"
PATTERN_CLUE = r'<text text-anchor="[^"]*" dy="\.35em" x="([0-9]+(?:\.[0-9]+)?)" y="([0-9]+(?:\.[0-9]+)?)"[^>]*class="pz-t pz-t-aq-clue"[^>]*>([0-9]+)<\/text>'

DIMS = {
    "small":1,
    "medium":3,
    "large":6
}

SIZES = {
    "small":6,
    "medium":10,
    "large":15
}

def decode_html(dimension:str) -> Aquarium:
    assert dimension in DIMS, f"Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")

    size = SIZES[dimension]
    clues_brut = misc.get_items(
        html,
        PATTERN_CLUE,
        lambda xs,ys,v: (int(float(ys)-61)//31,int(float(xs)-61)//31, int(v))
    )
    clues_top = [-1]*size
    clues_left = [-1]*size
    for iline,icol,v in clues_brut:
        if iline < 0:
            clues_top[icol] = v
        else:
            clues_left[iline] = v
    z = misc.get_path(html,size,size,offset=41.5)
    return Aquarium(z, clues_top + clues_left)


