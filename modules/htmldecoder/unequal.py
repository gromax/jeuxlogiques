"""
Décodeur pour le site https://fr.puzzle-futoshiki.com/
"""

import re
from playwright.sync_api import sync_playwright
from modules.container.unequal import Data, CONSTRAINT
from modules.primitives.types import PAIRE
from modules.primitives.direction import Direction

URL = "https://fr.puzzle-futoshiki.com/"

SIZES = [
    "futoshiki-5x5-easy/",
    "futoshiki-5x5-normal/",
    "futoshiki-5x5-hard/",
    "futoshiki-7x7-easy/",
    "futoshiki-7x7-normal/",
    "futoshiki-7x7-hard/"
]

DIRS = {
    "up":Direction.UP,
    "down":Direction.DOWN,
    "left":Direction.LEFT,
    "right":Direction.RIGHT
}

OFFSETS = {
    Direction.LEFT:(1,32), # (top,left) offset
    Direction.RIGHT:(1,31),
    Direction.UP:(32,1),
    Direction.DOWN:(31,1)
}

def decode_html(url_complement:str) -> Data:
    """
    Décodeur pour le site https://fr.puzzle-futoshiki.com/
    """
    url = URL+SIZES[0] if url_complement == "" else URL + SIZES[int(url_complement)]
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        # attendre que la page soit chargée
        page.wait_for_load_state("networkidle")
        html = page.content()
        browser.close()
    return __decode(html)

def __decode(html:str) -> Data:
    """
    Décode le code html pour extraire le jeu
    """
    # détection de la taille
    # exemple : <div class="cell selectable" style="top: 1px; left: 1px; width: 28px; height: 28px;"><div class="number" style="position: absolute; top: 0px; left: 0px; width: 28px; height: 28px;"></div><div class="pencil" style="display: none; position: absolute; top: 0px; left: 0px; width: 28px; height: 28px;"><div class="pencilNumber pencilNumber1" style="position: absolute; top: 0px; left: 0px; width: 9px; height: 14px;">1</div><div class="pencilNumber pencilNumber2" style="position: absolute; top: 0px; left: 9px; width: 9px; height: 14px;">2</div><div class="pencilNumber pencilNumber3" style="position: absolute; top: 0px; left: 18px; width: 9px; height: 14px;">3</div><div class="pencilNumber pencilNumber4" style="position: absolute; top: 14px; left: 0px; width: 9px; height: 14px;">4</div><div class="pencilNumber pencilNumber5" style="position: absolute; top: 14px; left: 9px; width: 9px; height: 14px;">5</div></div></div>
    pattern = r'<div\s*class="cell\s*selectable[^>]*>\s*<div class="number"[^>]*>([0-9]*)<\/div>'
    knowns:dict[PAIRE,int] = {}
    numbers = [item for item in re.findall(pattern, html)]
    size = int(len(numbers)**0.5)
    for index, number_str in enumerate(numbers):
         iline = index//size
         icol = index%size
         if number_str != "":
             knowns[iline, icol] = int(number_str)
    # détection des symboles d'inégalité
    #<div class="condition condition-down icon icon-down-open" style="top: 169px; left: 1px; width: 30px; height: 15px;"></div>
    constraints:list[CONSTRAINT] = []

    pattern = r'<div\s*class="condition condition-(down|up|left|right)[^"]*" style="top: (-?[0-9]*)px; left: (-?[0-9]*)px;'
    for (dir, top_str, left_str) in re.findall(pattern, html):
        assert dir in DIRS
        d = DIRS[dir]
        top_pixels = int(top_str)
        left_pixels = int(left_str)
        offset_top, offset_left = OFFSETS[d]
        iline = (top_pixels - offset_top)//46
        icol = (left_pixels - offset_left)//46
        # iline, icol tombe toujours sur le symbole à gauche ou au dessus
        if d == Direction.UP:
            iline+=1 # le point de départ doit être la case du dessous
        elif d == Direction.LEFT:
            icol+=1 # le point de départ doit être la case de droite
        di, dj = d.delta()
        c = ((iline,icol),(iline+di,icol+dj))
        constraints.append(c)
    return Data(size, knowns, tuple(constraints))
