from modules.container.tracks import Tracks
import modules.htmldecoder.misc as html
from random import randrange



URL = "https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/tracks"

DIMS = {
    "easy":"8x8de",
    "tricky":"8x8dt",
    "wide":"20x6dt"
}

MAX_COUNTS = 100

def decode_html(dimension:str) -> Tracks:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    game_id:str|None = None
    counts = 0
    while game_id is None and counts<MAX_COUNTS:
        counts += 1
        seed = randrange(10**11,10**12)
        url = f"{URL}#{DIMS[dimension]}%{seed}"
        game_id = html.get_node_attr(url, "#permalink-desc", "href")
    assert game_id is not None, "Nombre de tentatives dépassé."
    return Tracks.decode(game_id[1:])
