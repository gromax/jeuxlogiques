from modules.container.range import Range
import modules.htmldecoder.misc as html
from random import randrange



URL = "https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/range"

DIMS = {
    "small":"5x8",
    "medium":"7x7",
    "large":"12x8",
    "wide":"7x20"
}

MAX_COUNTS = 100

def decode_html(dimension:str) -> Range:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    game_id:str|None = None
    counts = 0
    while game_id is None and counts<MAX_COUNTS:
        counts += 1
        seed = randrange(10**11,10**12)
        url = f"{URL}#{DIMS[dimension]}%{seed}"
        game_id = html.get_node_attr(url, "#permalink-desc", "href")
    assert game_id is not None, "Nombre de tentatives dépassé."
    return Range.decode(game_id[1:])
