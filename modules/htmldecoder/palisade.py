from modules.container.palisade import Palisade
import modules.htmldecoder.misc as html
from random import randrange



URL = "https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/palisade"

DIMS = {
    "small":"5x5n5",
    "medium":"10x8n8"
}
MAX_COUNTS = 100

def decode_html(dim:str) -> Palisade:
    assert dim in DIMS, f"Difficulté/Taille : choisir parmi [{",".join(DIMS.keys())}]"
    game_id:str|None = None
    counts = 0
    while game_id is None and counts<MAX_COUNTS:
        counts += 1
        seed = randrange(10**11,10**12)
        url = f"{URL}#{DIMS[dim]}%{seed}"
        game_id = html.get_node_attr(url, "#permalink-desc", "href")
    assert game_id is not None, "Nombre de tentatives dépassé."
    return Palisade.decode(game_id[1:])
