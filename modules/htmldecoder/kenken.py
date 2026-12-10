from modules.container.kenken import Kenken
import modules.htmldecoder.misc as html
from random import randrange



URL = "https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/keen"

SIZES = {
    "small":"6x6dn",
    "large":"9x9dn"
}
MAX_COUNTS = 100
def decode_html(size:str) -> Kenken:
    assert size in SIZES, f"Taille : choisir parmi [{"".join(SIZES.keys())}]"
    game_id:str|None = None
    counts = 0
    while game_id is None and counts<MAX_COUNTS:
        counts += 1
        seed = randrange(10**11,10**12)
        url = f"{URL}#{SIZES[size]}%{seed}"
        game_id = html.get_node_attr(url, "#permalink-desc", "href")
    assert game_id is not None, "Nombre de tentatives dépassé."
    return Kenken.decode(game_id[1:])
