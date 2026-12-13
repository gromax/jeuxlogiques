import re
from modules.container.yingyang import YingYang
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-yin-yang.com/"

# noirs
PATTERN_BLACK = r'.*<g class="pz-s-yy-stone-b"[^>]*><path[^>]*d="([^"]*)"[^>]*></path></g>'

# blancs
PATTERN_WHITE = r'.*<g class="pz-s-yy-stone-w"[^>]*><path[^>]*d="([^"]*)"[^>]*></path></g>'

DIMS = {
    "easy":4,
    "medium":5
}

SIZES = {
    "easy":10,
    "medium":10
}

def decode_html(dimension:str) -> YingYang:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    size = SIZES[dimension]

    clues:dict[tuple[int,int],bool] = {}

    m_black = re.match(PATTERN_BLACK, html)
    assert m_black is not None
    path_black = m_black.group(1)

    for xs,ys in re.findall(r'M([0-9]+) ([0-9]+)', path_black):
        x = (int(xs)-6)//23
        y = (int(ys)-17)//23
        clues[y,x] = True

    m_white = re.match(PATTERN_WHITE, html)
    assert m_white is not None
    path_white = m_white.group(1)

    for xs,ys in re.findall(r'M([0-9]+) ([0-9]+)', path_white):
        x = (int(xs)-6)//23
        y = (int(ys)-17)//23
        clues[y,x] = False

    return YingYang(size, size, clues)
