from modules.container.slant import Slant
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-slant.com/"
PATTERN_SIZE = r'<div[^>]*class="cell\s*selectable[^>]*>'
PATTERN_CLUE = r'<div\s*class="task" style="top: (-?[0-9]*)px; left: (-?[0-9]*)px;">([0-4])<\/div>'

DIMS = {
    "small":3,
    "medium":5
}

def decode_html(url_complement:str) -> Slant:
    """
    Décodeur pour le site https://fr.puzzle-slant.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = misc.get_html(url, '#game')
    size = misc.get_size(html, PATTERN_SIZE)
    brut_clues = misc.get_items(
        html,
        PATTERN_CLUE,
        lambda top, left, value: ((int(top) + 8)//31, (int(left)+8)//31, int(value))
    )
    clues = {(iline,icol):v for (iline,icol,v) in brut_clues}
    return Slant(size, size, clues)
