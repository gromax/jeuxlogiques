from modules.container.pearl import Pearl
import modules.htmldecoder.misc as html
from random import randrange

URL = "https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/pearl"

DIMS = {
    "easy":"8x8de",
    "tricky":"8x8dt"
}
MAX_COUNTS = 100
def decode_html(dimension:str) -> Pearl:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    game_id:str|None = None
    counts = 0
    while game_id is None and counts<MAX_COUNTS:
        counts += 1
        seed = randrange(10**11,10**12)
        url = f"{URL}#{DIMS[dimension]}%{seed}"
        game_id = html.get_node_attr(url, "#permalink-desc", "href")
    assert game_id is not None, "Nombre de tentatives dépassé."
    return Pearl.decode(game_id[1:])
