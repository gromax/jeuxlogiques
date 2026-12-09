"""
Décodeur pour le site https://fr.puzzle-norinori.com/
"""

from modules.container.norinori import Norinori
from modules.htmldecoder.misc import get_html, get_zones

URL = "https://fr.puzzle-norinori.com/"

def decode_html(url_complement:str) -> Norinori:
    """
    Décodeur pour le site https://fr.puzzle-norinori.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = get_html(url, "#game")
    z = get_zones(html)
    return Norinori(z)
