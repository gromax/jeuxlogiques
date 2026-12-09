"""
Décodeur pour le site https://fr.puzzle-loop.com/
"""

from modules.container.loopy import Loopy
from modules.htmldecoder.misc import get_html, clues_to_dict, get_size

URL = "https://fr.puzzle-loop.com/"
PATTERN = r'<div class="loop-task-cell" style="position: absolute; top: [0-9]+px; left: [0-9]+px; width: 20px; height: 20px;">([0-4]?)<\/div>'

def decode_html(url_complement:str) -> Loopy:
    """
    Décodeur pour le site https://fr.puzzle-loop.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = get_html(url, "#game")
    size = get_size(html, PATTERN)
    clues = clues_to_dict(html, PATTERN, size)
    return Loopy(size, size, clues)
