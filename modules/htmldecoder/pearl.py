"""
Décodeur pour le site https://fr.puzzle-masyu.com/
"""

from modules.container.pearl import Pearl
from modules.htmldecoder.misc import get_html, clues_to_dict, get_item, get_items

URL = "https://fr.puzzle-masyu.com/"
PATTERN_SIZE = r'<div class="board-back" style="position: absolute; top: 15px; left: 15px; width: ([0-9]+)px; height: ([0-9]+)px; z-index: 100;">'
PATTERN =r'<div class="loop-dot  dot-(black|white)" tabindex="-1" style="position: absolute; top: ([0-9]+)px; left: ([0-9]+)px;"></div>'

def decode_html(url_complement:str) -> Pearl:
    """
    Décodeur pour le site https://fr.puzzle-masyu.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = get_html(url, "#game")
    width,height = get_item(
        html,
        PATTERN_SIZE,
        lambda w,h:(int(w)//31+1,int(h)//31+1)
    )
    list_clues = get_items(
        html,
        PATTERN,
        lambda name, top, left:(name=="black",int(top)//31,int(left)//31)
    )
    clues = {(iline,icol):black for (black,iline,icol) in list_clues}
    return Pearl(width, height, clues)


