"""
Décodeur pour le site https://fr.puzzle-hitori.com/
"""

from modules.container.hitori import Data
from modules.htmldecoder.misc import get_html, get_list_int, get_size

URL = "https://fr.puzzle-hitori.com/"
PATTERN = r'<div[^>]*class="cell [^>]*><div [^>]*>([0-9]+)</div>'

def decode_html(url_complement:str) -> Data:
    """
    Décodeur pour le site https://fr.puzzle-hitori.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = get_html(url, "#game")
    size = get_size(
        html,
        PATTERN
    )
    clues = get_list_int(html, PATTERN)
    return Data(size, size, tuple(clues))

