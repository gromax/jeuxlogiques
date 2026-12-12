"""
Décodeur pour le site https://fr.puzzle-norinori.com/
"""

from modules.container.norinori import Norinori
from modules.primitives.zones import Zones
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-norinori.com/"

DIMS = {
    "small":2,
    "medium":5
}

def decode_html(dimension:str) -> Norinori:
    """
    Décodeur pour le site https://fr.puzzle-norinori.com/
    """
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
    return Norinori(z)
    
    

