"""
Décodeur pour le site https://fr.puzzle-kurodoko.com/
"""

from modules.container.range import Range
import modules.htmldecoder.misc as htmltools

URL = "https://fr.puzzle-kurodoko.com/"
PATTERN = r'<div class="cell[^>]*>(?:<span class="clues1 clue1">)?([0-9]*)</'

DIMS = {
    "small":0,
    "medium":1
}

def decode_html(dimension:str)->Range:
    """
    Décodeur pour le site https://fr.puzzle-kurodoko.com/
    """
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = htmltools.get_html(url, "#game")
    size = htmltools.get_size(html, PATTERN)
    clues = htmltools.clues_to_dict(html, PATTERN, size)
    return Range(size, size, clues)


