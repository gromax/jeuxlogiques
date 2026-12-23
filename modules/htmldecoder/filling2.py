from modules.container.filling import Filling
import modules.htmldecoder.misc as html
from random import randrange



URL = "https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/filling"

DIMS = {
    "small":"7x9",
    "medium":"9x13",
    "large":"17x13",
    "wide":"6x20"
}

MAX_COUNTS = 100

def decode_html(dimension:str) -> Filling:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    game_id:str|None = None
    counts = 0
    while game_id is None and counts<MAX_COUNTS:
        counts += 1
        seed = randrange(10**11,10**12)
        url = f"{URL}#{DIMS[dimension]}%{seed}"
        game_id = html.get_node_attr(url, "#permalink-desc", "href")
    assert game_id is not None, "Nombre de tentatives dépassé."
    return Filling.decode(game_id[1:])
