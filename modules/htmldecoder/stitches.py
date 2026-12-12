from modules.container.stitches import Stitches
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-stitches.com/"
PATTERN_SIDE_TOP = r'<div class="cell task v"[^>]*>([0-9]*)<'
PATTERN_SIDE_LEFT = r'<div class="cell task h"[^>]*>([0-9]*)<'

DIMS = {
    "small1":0,
    "medium1":2,
    "medium2":4
}

def decode_html(dimension:str) -> Stitches:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    n = int(dimension[-1])
    z = misc.get_zones(html)
    clues = misc.get_list_int(html, PATTERN_SIDE_TOP) + misc.get_list_int(html,PATTERN_SIDE_LEFT)
    return Stitches(z, clues,n)


    
