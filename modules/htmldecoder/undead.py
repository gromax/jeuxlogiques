from modules.container.undead import Undead
import modules.htmldecoder.misc as html
from random import randrange



URL = "https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/undead"

DIFFICULTIES = {
    "easy":"5x5de",
    "normal":"6x6dn",
    "large":"7x7dt"
}
MAX_COUNTS = 100
def decode_html(difficulty:str) -> Undead:
    assert difficulty in DIFFICULTIES, f"Difficulté : choisir parmi [{"".join(DIFFICULTIES.keys())}]"
    game_id:str|None = None
    counts = 0
    while game_id is None and counts<MAX_COUNTS:
        counts += 1
        seed = randrange(10**11,10**12)
        url = f"{URL}#{DIFFICULTIES[difficulty]}%{seed}"
        game_id = html.get_node_attr(url, "#permalink-desc", "href")
    assert game_id is not None, "Nombre de tentatives dépassé."
    return Undead.decode(game_id[1:])
