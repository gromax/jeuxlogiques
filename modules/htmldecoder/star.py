from modules.container.star import Star
from modules.htmldecoder.misc import get_html, get_zones

URL = "https://fr.puzzle-star-battle.com/"

DIMS = {
    "small1":1,
    "medium1":3,
    "medium2":5,
    "large3":7
}

def decode_html(dimension:str) -> Star:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    spz = int(dimension[-1])
    html = get_html(url, "#game")
    z = get_zones(html)
    return Star(z, spz)