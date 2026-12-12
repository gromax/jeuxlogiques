from modules.container.domino import Domino
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-dominosa.com/"
PATTERN = r'<text text-anchor="middle" dy="\.35em" x="([0-9]+(?:\.[0-9]+)?)" y="([0-9]+(?:\.[0-9]+)?)"[^>]*>([0-9]+)</text>'


DIMS = {
    "small":6,
    "medium":7,
    "large":1
}

def decode_html(dimension:str) -> Domino:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    width = {"small":6, "medium":7, "large":8}[dimension]
    dclues = misc.get_items(
        html,
        PATTERN,
        lambda x,y,k:(int(float(y)-23.5)//30,int(float(x)-23.5)//30,int(k))
    )
    dclues.sort()
    height = len(dclues)//width
    clues = [k for _,_,k in dclues]
    return Domino(width, height, tuple(clues))

