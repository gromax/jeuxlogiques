"""
Décodeur pour le site https://fr.puzzle-hitori.com/
"""

from modules.container.hitori import Hitori
import modules.htmldecoder.misc as html_misc
from random import randrange

URL = "https://fr.puzzle-hitori.com/"
PATTERN = r'<div[^>]*class="cell [^>]*><div [^>]*>([0-9]+)</div>'
SIZES = {
    "small":1,
    "medium":3
}

def decode_html_2(difficulty_size:str) -> Hitori:
    """
    Décodeur pour le site https://fr.puzzle-hitori.com/
    """
    assert difficulty_size in SIZES, f"Taille : choisir parmi [{"".join(SIZES.keys())}]"
    url = URL + f"?size={SIZES[difficulty_size]}"
    html = html_misc.get_html(url, "#game")
    size = html_misc.get_size(
        html,
        PATTERN
    )
    clues = html_misc.get_list_int(html, PATTERN)
    return Hitori(size, size, tuple(clues))




URL = "https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/singles"

DIFFICULTIES = {
    "small":"5x5de",
    "medium":"8x8dt"
}
MAX_COUNTS = 100
def decode_html(difficulty:str) -> Hitori:
    assert difficulty in DIFFICULTIES, f"Difficulté : choisir parmi [{"".join(DIFFICULTIES.keys())}]"
    game_id:str|None = None
    counts = 0
    while game_id is None and counts<MAX_COUNTS:
        counts += 1
        seed = randrange(10**11,10**12)
        url = f"{URL}#{DIFFICULTIES[difficulty]}%{seed}"
        game_id = html_misc.get_node_attr(url, "#permalink-desc", "href")
    assert game_id is not None, "Nombre de tentatives dépassé."
    return Hitori.decode(game_id[1:])
