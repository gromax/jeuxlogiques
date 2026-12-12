from modules.container.loopy import Loopy
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-loop.com/"
PATTERN = r'<div class="loop-task-cell" style="position: absolute; top: [0-9]+px; left: [0-9]+px; width: 20px; height: 20px;">([0-4]?)<\/div>'

DIMS = {
    "small":4,
    "medium":10
}

def decode_html(dimension:str) -> Loopy:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    size = misc.get_size(html, PATTERN)
    clues = misc.clues_to_dict(html, PATTERN, size)
    return Loopy(size, size, clues)
