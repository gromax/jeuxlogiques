"""
Décodeur pour le site https://fr.puzzle-nurikabe.com/
"""

from modules.container.nurikabe import Nurikabe
from modules.htmldecoder.misc import get_html, get_size, clues_to_dict

URL = "https://fr.puzzle-nurikabe.com/"
PATTERN = r'<div[^>]*class="[^"]*cell\s([^"]*)"[^>]*>([0-9]*)</div>'

def decode_html(url_complement:str)->Nurikabe:
    """
    Décodeur pour le site https://fr.puzzle-nurikabe.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = get_html(url, "#game")
    size = get_size(html, PATTERN)
    clues = clues_to_dict(html, PATTERN, size)
    return Nurikabe(size, size, clues)