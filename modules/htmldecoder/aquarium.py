"""
Décodeur pour le site https://fr.puzzle-aquarium.com/
"""

from modules.container.aquarium import Aquarium
from modules.htmldecoder.misc import get_html, get_zones, get_list_int

URL = "https://fr.puzzle-aquarium.com/"
PATTERN_SIDE_TOP = r'<div class="cell task v"[^>]*>([0-9]*)'
PATTERN_SIDE_LEFT = r'<div class="cell task h"[^>]*>([0-9]*)<'

SIZES = {
    "small":1,
    "medium":3,
    "large":6
}

def decode_html(size:str) -> Aquarium:
    """
    Décodeur pour le site https://fr.puzzle-aquarium.com/
    """
    assert size in SIZES, f"Taille : choisir parmi [{"".join(SIZES.keys())}]"
    url = URL + f"?size={SIZES[size]}"
    html = get_html(url, "#game")
    z = get_zones(html)
    clues = get_list_int(html, PATTERN_SIDE_TOP) + get_list_int(html, PATTERN_SIDE_LEFT)
    return Aquarium(z, clues)

