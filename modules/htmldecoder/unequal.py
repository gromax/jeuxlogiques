from modules.container.unequal import Unequal
from modules.primitives.direction import Direction
import modules.htmldecoder.misc as misc
import re

URL = "https://fr.puzzle-futoshiki.com/"
PATTERN_CLUE = r'<text text-anchor="middle" dy="\.35em" x="([0-9]+(?:\.[0-9]+)?)" y="([0-9]+(?:\.[0-9]+)?)"[^>]*class="pz-t pz-t-given pz-clue"[^>]*>([0-9])</text>'
PATTERN_INEQ = r'.*<g class="pz-l-glyph-given" shape-rendering="geometricPrecision"><path class="pz-s-sign pz-stroke" d="([^"]*)"[^>]*></path></g>'

DIMS = {
    "easy":"futoshiki-5x5-easy/",
    "medium":"futoshiki-5x5-normal/",
    "hard":"futoshiki-5x5-hard/",
    "large":"futoshiki-7x7-easy/"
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
        lambda x,y,v:(int(float(y))//46, int(float(x))//46, int(v))
    )
    size = 7 if dimension == "large" else 5
    knowns = {(iline, icol):value for iline,icol,value in numbers}
    m = re.match(PATTERN_INEQ, html)
    assert m is not None
    path = m.group(1)
    constraints = []
    for x1s,y1s,x2s,y2s,x3s,y3s in re.findall(r'M([0-9]+(?:\.[0-9]+)?) ([0-9]+(?:\.[0-9]+)?)L([0-9]+(?:\.[0-9]+)?) ([0-9]+(?:\.[0-9]+)?)L([0-9]+(?:\.[0-9]+)?) ([0-9]+(?:\.[0-9]+)?)', path):
        x1 = float(x1s)
        y1 = float(y1s)
        x2 = float(x2s)
        y2 = float(y2s)
        x3 = float(x3s)
        y3 = float(y3s)
        if y1 == y3 and y2>y1:
            # symbole dessus>dessous
            icol = int(x1)//46
            iline = int(y1)//46 - 1
            constraints.append( ((iline,icol),(iline+1,icol)) )
        elif y1 == y3 and y2<y1:
            # symbole dessus<dessous
            icol = int(x1)//46
            iline = int(y1)//46 - 1
            constraints.append( ((iline+1,icol),(iline,icol)) )
        elif x1 == x3 and x2>x1:
            # symbole gauche>droite
            icol = int(x1)//46 - 1
            iline = int(y1)//46
            constraints.append( ((iline,icol),(iline,icol+1)) )
        else:
            # symbole gauche<droite
            icol = int(x1)//46 - 1
            iline = int(y1)//46
            constraints.append( ((iline,icol+1),(iline,icol)) )
    return Unequal(size, knowns, tuple(constraints))
