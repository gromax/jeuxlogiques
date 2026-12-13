"""
Décodeur pour le site https://fr.puzzle-heyawake.com/
"""

from modules.container.heyawake import Heyawake
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-heyawake.com/"
PATTERN = r'<text text-anchor="middle" dy="\.35em" x="([0-9]+)" y="([0-9]+)"[^>]*class="pz-t pz-t-hy-num"[^>]*>([0-9])</text>'

DIMS = {
    "small":1,
    "medium":3,
    "large":7
}

SIZES = {
    "small":6,
    "medium":8,
    "large":10
}

def decode_html(dimension:str) -> Heyawake:
    """
    Décodeur pour le site https://fr.puzzle-heyawake.com/
    """
    assert dimension in DIMS, f"Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    size = SIZES[dimension]
    z = misc.get_path(html,size,size)
    numbers_brut = misc.get_items(
        html,
        PATTERN,
        lambda xs, ys, vs: ((int(ys)-25)//31,(int(xs)-25)//31,int(vs))
    )
    clues = {(iline,icol):v for iline,icol,v in numbers_brut}
    return Heyawake(z, clues)


