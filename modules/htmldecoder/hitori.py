from modules.container.hitori import Hitori
import modules.htmldecoder.misc as html_misc
from random import randrange

URL = "https://fr.puzzle-hitori.com/"
PATTERN = r'<div[^>]*class="cell [^>]*><div [^>]*>([0-9]+)</div>'
DIMS = {
    "small":1,
    "medium":3
}

def decode_html(dimension:str) -> Hitori:
    assert dimension in DIMS, f"Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = html_misc.get_html(url, "#game")
    size = html_misc.get_size(
        html,
        PATTERN
    )
    clues = html_misc.get_list_int(html, PATTERN)
    return Hitori(size, size, tuple(clues))
