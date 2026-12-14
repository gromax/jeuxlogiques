from modules.container.star import Star
import modules.htmldecoder.misc as misc
from modules.primitives.zones import Zones

URL = "https://fr.puzzle-star-battle.com/"

DIMS = {
    "small1":1,
    "medium1":3,
    "medium2":5,
    "large3":7
}

SIZES = {
    "small1":6,
    "medium1":8,
    "medium2":10,
    "large3":14
}

def decode_html(dimension:str) -> Star:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    spz = int(dimension[-1])
    size = SIZES[dimension]
    path_str = misc.get_node_attr(
        url,
        "g.pz-l-edge-given > path",
        "d"
    )
    path = misc.svg_path_to_coords(path_str or "")
    z = Zones.from_path(size, size, path)
    return Star(z, spz)