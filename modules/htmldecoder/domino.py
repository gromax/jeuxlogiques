"""
Décodeur pour le site https://fr.puzzle-dominosa.com/
"""

from modules.container.domino import Domino
from modules.htmldecoder.misc import get_html, get_list_int, get_item

URL = "https://fr.puzzle-dominosa.com/"
PATTERN = r'<div class="cell [^>]*><div [^>]*><span>([0-9]+)</span>'
PATTERN_SIZE = r'<div class="board-back" style="position: absolute; top: 5px; left: 5px; width: ([0-9]+)px; height: ([0-9]+)px; background-color: rgb\(255, 255, 255\); z-index: 100;">'

def decode_html(url_complement:str) -> Domino:
    """
    Décodeur pour le site https://fr.puzzle-dominosa.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = get_html(url, "#game")
    width,height = get_item(
        html,
        PATTERN_SIZE,
        lambda w,h:(int(w)//22,int(h)//22)
    )
    clues = get_list_int(html, PATTERN)
    return Domino(width, height, tuple(clues))

