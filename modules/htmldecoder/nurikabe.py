"""
Décodeur pour le site https://fr.puzzle-nurikabe.com/
"""

from modules.container.nurikabe import Nurikabe
from modules.htmldecoder.misc import get_html, get_size, clues_to_dict

URL = "https://fr.puzzle-nurikabe.com/"
PATTERN = r'<div[^>]*class="[^"]*cell [^"]*"[^>]*>([0-9]*)</div>'
SIZES = {
    "small":2,
    "medium":5
}


def decode_html(difficulty_size:str)->Nurikabe:
    """
    Décodeur pour le site https://fr.puzzle-nurikabe.com/
    """
    assert difficulty_size in SIZES, f"Taille : choisir parmi [{"".join(SIZES.keys())}]"
    url = URL + f"?size={SIZES[difficulty_size]}"
    html = get_html(url, "#game")
    size = get_size(html, PATTERN)
    clues = clues_to_dict(html, PATTERN, size)
    return Nurikabe(size, size, clues)