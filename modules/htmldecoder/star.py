"""
Décodeur pour le site https://fr.puzzle-star-battle.com/
"""

from modules.container.star import Data
from modules.htmldecoder.misc import get_html, get_zones

URL = "https://fr.puzzle-star-battle.com/"

STARS = {
    1:1,
    15:1, # facile
    2:1,
    3:1,
    4:1,
    17:2, # facile
    5:2,
    6:2,
    18:3,
    7:3,
    8:3
}

def decode_html(url_complement:str) -> Data:
    """
    Décodeur pour le site https://fr.puzzle-star-battle.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    spz = 1
    if (url_complement):
        spz = STARS.get(int(url_complement),1)
    html = get_html(url, "#game")
    z = get_zones(html)
    return Data(z, spz)