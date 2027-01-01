"""
Décodeur pour le site https://fr.puzzle-lits.com/
"""

from modules.container.lits import Lits
from modules.primitives.zones import Zones
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-lits.com/"

DIMS = {
    "small":2,
    "medium":4
}

def decode_html(dimension:str) -> Lits:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    path_str = misc.get_node_attr(
        url,
        "g.pz-l-edge-given > path",
        "d"
    )
    path = misc.svg_path_to_coords(path_str or "")
    size = {"small":8, "medium":10}[dimension]
    z = Zones.from_path(size, size, path)
    return Lits(z)
    
    

