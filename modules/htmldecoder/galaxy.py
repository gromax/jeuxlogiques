from typing import cast
from modules.container.galaxy import Galaxy
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-galaxies.com/"
PATTERN_STAR = r'<div class="loop-dot dot-white" tabindex="-1" style="position: absolute; top: ([0-9]*(?:.5)?)px; left: ([0-9]*(?:.5)?)px;"></div>'
PATTERN_SIZE = r'<div class="loop-task-cell"'

DIMS = {
    "small":2,
    "medium":4
}

def decode_html(dimension:str) -> Galaxy:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    stars = cast(
        list[tuple[int,int]],
        misc.get_items(
            html,
            PATTERN_STAR,
            lambda top, left:(int((float(top)-14)/14.5), int((float(left)-14)/14.5))
        )
    )
    size = misc.get_size(html, PATTERN_SIZE)
    return Galaxy(size,size, stars)