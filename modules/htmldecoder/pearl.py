"""
Décodeur pour le site https://fr.puzzle-masyu.com/
"""

from modules.container.pearl import Pearl
import modules.htmldecoder.misc as html
from random import randrange
import re

"""
L'ancienne url est passée en svg et est pénible à lire

URL = "https://fr.puzzle-masyu.com/"
PATTERN_SIZE = r'<div class="board-back" style="position: absolute; top: 15px; left: 15px; width: ([0-9]+)px; height: ([0-9]+)px; z-index: 100;">'
PATTERN =r'<div class="loop-dot  dot-(black|white)" tabindex="-1" style="position: absolute; top: ([0-9]+)px; left: ([0-9]+)px;"></div>'

def decode_html(url_complement:str) -> Pearl:
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    html = get_html(url, "#game")
    print(html)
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
"""

URL = "https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/pearl"

DIFFICULTIES = {
    "easy":"8x8de",
    "tricky":"8x8dt"
}
MAX_COUNTS = 100
def decode_html(difficulty:str) -> Pearl:
    assert difficulty in DIFFICULTIES, f"Difficulté : choisir parmi [{"".join(DIFFICULTIES.keys())}]"
    game_id:str|None = None
    counts = 0
    while game_id is None and counts<MAX_COUNTS:
        counts += 1
        seed = randrange(10**11,10**12)
        url = f"{URL}#{DIFFICULTIES[difficulty]}%{seed}"
        game_id = html.get_node_attr(url, "#permalink-desc", "href")
    assert game_id is not None, "Nombre de tentatives dépassé."
    return Pearl.decode(game_id[1:])
