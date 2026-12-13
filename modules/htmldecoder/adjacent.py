from modules.container.adjacent import Adjacent, CONSTRAINT
from modules.primitives.types import PAIRE
from modules.primitives.direction import Direction
import modules.htmldecoder.misc as misc
import re

URL = "https://fr.puzzle-futoshiki.com/"
PATTERN_CLUE = r'<text text-anchor="middle" dy=".35em" x="([0-9]+(?:\.[0-9]+)?)" y="([0-9]+(?:\.[0-9]+)?)"[^>]*class="pz-t pz-t-given">([0-9])</text>'
PATTERN_SYMB = r'.*<path class="pz-s-dot" d="([^"]*)"[^>]*></path>'

DIMS = {
    "easy":"renzoku-5x5-easy/",
    "medium":"renzoku-5x5-normal/",
    "hard":"renzoku-5x5-hard/",
}

def decode_html(dimension:str) -> Adjacent:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + DIMS[dimension]
    html = misc.get_html(url, "#game")
    numbers = misc.get_items(
        html,
        PATTERN_CLUE,
        lambda x,y,v:(int(float(y))//46, int(float(x))//46, int(v))
    )
    size = 5
    knowns = {(index//size, index%size):value for index,value in enumerate(numbers) if value>0}
    m = re.match(PATTERN_SYMB, html)
    assert m is not None
    path = m.group(1)
    constraints:list[CONSTRAINT] = []
    for xs,ys in re.findall(r'M([0-9]+(?:\.[0-9]+)?) ([0-9]+(?:\.[0-9]+)?)', path):
        x = (int(float(xs))-30)//23
        y = (int(float(ys))-30)//23
        # Les x et y sont en demi cases sachant que 0,0 tombr au milieu
        # du premier carré. une valeur impaire tombe donc entre 2 carré.
        if y%2 == 1:
            # symbole dans un sens vertical
            constraints.append((y//2, x//2, Direction.DOWN))
        else:
            assert x%2 == 1
            # symbole en sens horizontal
            constraints.append((y//2, x//2, Direction.RIGHT))
    return Adjacent(size, knowns, tuple(constraints))
