"""
Décodeur pour le site fr.puzzle-galaxies.com
"""
from typing import cast
from modules.container.galaxy import Galaxy
from modules.htmldecoder.misc import get_html, get_items, get_size

URL = "https://fr.puzzle-galaxies.com/"
PATTERN_STAR = r'<div class="loop-dot dot-white" tabindex="-1" style="position: absolute; top: ([0-9]*(?:.5)?)px; left: ([0-9]*(?:.5)?)px;"></div>'
PATTERN_SIZE = r'<div class="loop-task-cell"'

def decode_html(url_complement:str) -> Galaxy:
    """
    Décodeur pour le site https://fr.puzzle-galaxies.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = get_html(url, "#game")
    stars = cast(
        list[tuple[int,int]],
        get_items(
            html,
            PATTERN_STAR,
            lambda top, left:(int((float(top)-14)/14.5), int((float(left)-14)/14.5))
        )
    )
    size = get_size(html, PATTERN_SIZE)
    return Galaxy(size,size, stars)