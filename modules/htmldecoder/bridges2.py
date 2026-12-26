from modules.container.bridges import Bridges
import modules.htmldecoder.misc as html
from random import randrange

URL = "https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/bridges"

DIMS = {
    "small":"7x7i30e10m2d1",
    "medium":"10x10i30e10m2d1",
    "large":"15x15i30e10m2d2"
}
MAX_COUNTS = 100
def decode_html(dimension:str) -> Bridges:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    game_id:str|None = None
    counts = 0
    while game_id is None and counts<MAX_COUNTS:
        counts += 1
        seed = randrange(10**11,10**12)
        url = f"{URL}#{DIMS[dimension]}%{seed}"
        game_id = html.get_node_attr(url, "#permalink-desc", "href")
    assert game_id is not None, "Nombre de tentatives dépassé."
    return Bridges.decode(game_id[1:])
