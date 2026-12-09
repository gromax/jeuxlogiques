"""
Décodeur pour le site https://fr.puzzle-heyawake.com/
"""

from modules.container.heyawake import Heyawake
from modules.htmldecoder.misc import get_html, get_zones
from modules.htmldecoder.misc import clues_to_dict

URL = "https://fr.puzzle-heyawake.com/"
PATTERN = r'<div[^>]*class="cell [^>]*>(?:<div class="number"[^>]*>)?([0-9]*)</div>'

def decode_html(url_complement:str) -> Heyawake:
    """
    Décodeur pour le site https://fr.puzzle-heyawake.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = get_html(url, "#game")
    z = get_zones(html)
    clues = clues_to_dict(html, PATTERN, z.width)
    return Heyawake(z, clues)


