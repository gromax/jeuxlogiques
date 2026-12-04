"""
Décodeur pour le site https://fr.puzzle-stitches.com/
"""

from modules.container.stitches import Data
from modules.htmldecoder.misc import get_html, get_list_int, get_zones

URL = "https://fr.puzzle-stitches.com/"
PATTERN_SIDE_TOP = r'<div class="cell task v"[^>]*>([0-9]*)<'
PATTERN_SIDE_LEFT = r'<div class="cell task h"[^>]*>([0-9]*)<'

def decode_html(url_complement:str) -> Data:
    """
    Décodeur pour le site https://fr.puzzle-stitches.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = get_html(url, "#game")
    z = get_zones(html)
    clues = get_list_int(html, PATTERN_SIDE_TOP) + get_list_int(html,PATTERN_SIDE_LEFT)
    return Data(z, clues)


    
