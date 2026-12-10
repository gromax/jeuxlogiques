"""
Décodeur pour le site https://fr.puzzle-heyawake.com/
"""

from modules.container.heyawake import Heyawake
from modules.htmldecoder.misc import get_html, get_zones
from modules.htmldecoder.misc import clues_to_dict

URL = "https://fr.puzzle-heyawake.com/"
PATTERN = r'<div[^>]*class="cell [^>]*>(?:<div class="number"[^>]*>)?([0-9]*)</div>'

SIZES = {
    "small":1,
    "medium":3
}

def decode_html(size:str) -> Heyawake:
    """
    Décodeur pour le site https://fr.puzzle-heyawake.com/
    """
    assert size in SIZES, f"Taille : choisir parmi [{"".join(SIZES.keys())}]"
    url = URL + f"?size={SIZES[size]}"
    html = get_html(url, "#game")
    z = get_zones(html)
    clues = clues_to_dict(html, PATTERN, z.width)
    return Heyawake(z, clues)


