"""
Décodeur pour le site https://fr.puzzle-aquarium.com/
"""

from modules.container.aquarium import Aquarium
from modules.htmldecoder.misc import get_html, get_zones, get_list_int

URL = "https://fr.puzzle-aquarium.com/"
PATTERN_SIDE_TOP = r'<div class="cell task v"[^>]*>([0-9]*)'
PATTERN_SIDE_LEFT = r'<div class="cell task h"[^>]*>([0-9]*)<'

def decode_html(url_complement:str) -> Aquarium:
    """
    Décodeur pour le site https://fr.puzzle-aquarium.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = get_html(url, "#game")
    z = get_zones(html)
    clues = get_list_int(html, PATTERN_SIDE_TOP) + get_list_int(html, PATTERN_SIDE_LEFT)
    return Aquarium(z, clues)

