from modules.container.adjacent import Adjacent, CONSTRAINT
from modules.primitives.types import PAIRE
from modules.primitives.direction import Direction
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-futoshiki.com/"
PATTERN_CLUE = r'<div class="cell selectable[^>]*><div class="number"[^>]*>([0-9]*)<\/div>'
PATTERN_INEQ = r'<div class="condition condition-(down|right)[^"]*" style="top: ([0-9]*)px; left: ([0-9]*)px;'

DIMS = {
    "easy":"renzoku-5x5-easy/",
    "medium":"renzoku-5x5-normal/",
    "hard":"renzoku-5x5-hard/",
}

DIRS = {
    "down":Direction.DOWN,
    "right":Direction.RIGHT
}

def decode_html(dimension:str) -> Adjacent:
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
    constraints:list[CONSTRAINT] = misc.get_items(
        html,
        PATTERN_INEQ,
        lambda dir, top, left:((int(top)-1)//46,(int(left)-1)//46,DIRS[dir])
    )
  
    return Adjacent(size, knowns, tuple(constraints))
