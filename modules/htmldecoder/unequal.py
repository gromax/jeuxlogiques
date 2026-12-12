from modules.container.unequal import Unequal
from modules.primitives.direction import Direction
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-futoshiki.com/"
PATTERN_CLUE = r'<div\s*class="cell\s*selectable[^>]*>\s*<div class="number"[^>]*>([0-9]*)<\/div>'
PATTERN_INEQ = r'<div\s*class="condition condition-(down|up|left|right)[^"]*" style="top: (-?[0-9]*)px; left: (-?[0-9]*)px;'
DIMS = {
    "easy":"futoshiki-5x5-easy/",
    "medium":"futoshiki-5x5-normal/",
    "hard":"futoshiki-5x5-hard/"
}

DIRS = {
    "up":Direction.UP,
    "down":Direction.DOWN,
    "left":Direction.LEFT,
    "right":Direction.RIGHT
}

OFFSETS_LEFT = {
    "up":1,
    "down":1,
    "left":32 - 46, # on veut que la colonne obtenue soit celle du plus grand
    "right":31
}

OFFSETS_TOP = {
    "up":32-46, # on veut que la ligne obtenue soit celle du plus grand
    "down":31,
    "left":1,
    "right":1
}

def decode_html(dimension:str) -> Unequal:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + DIMS[dimension]
    html = misc.get_html(url, "#game")
    numbers = misc.get_items(
        html,
        PATTERN_CLUE,
        lambda value: -1 if value == "" else int(value)
    )
    size = int(len(numbers)**0.5)
    knowns = {(index//size, index%size):value for index,value in enumerate(numbers) if value>0}

    constraints = misc.get_items(
        html,
        PATTERN_INEQ,
        lambda dir, top, left:(DIRS[dir], (int(top)-OFFSETS_TOP[dir])//46, (int(left)-OFFSETS_LEFT[dir])//46)
    )
    return Unequal(size, knowns, constraints)
