"""
Décodeur pour le site fr.puzzle-yin-yang.com
"""

import re
from typing import List, Tuple, Dict
from playwright.sync_api import sync_playwright
from modules.container.towers import Data
from modules.primitives.direction import Direction
from modules.primitives.types import PAIRE

CONNEXIONS:Dict[str,List[Direction]] = {
    'start': [Direction.UP],
    'end': [Direction.UP],
    'straight':[Direction.UP, Direction.DOWN],
    'curve':[Direction.UP, Direction.RIGHT]
}

URL = "https://fr.puzzle-skyscrapers.com/"

def decode_html(url_complement:str) -> Data:
    """
    Décodeur pour le site https://fr.puzzle-skyscrapers.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)

        # attendre que la page soit chargée
        page.wait_for_load_state("networkidle")

        html = page.content()

        browser.close()
    return __decode(html)

    
def __decode( html:str) -> Data:
    size, knowns = __decode_knowns(html)
    clues = __decode_clues(html)
    return Data(size, clues, knowns)


def __decode_knowns(html:str) -> tuple[int, dict[PAIRE, int]]:
    """
    Décode le code html pour extraire le jeu
    """
    # morceaux de thermo
    pattern = r'<div\s*class="cell\s*selectable"[^>]*>[^<]*<div[^>]*>([0-9]*)<'
    format_fct = lambda v: int(v) if v.strip() != "" else -1
    brut_content = [format_fct(item) for item in re.findall(pattern, html)]
    size = int(len(brut_content)**0.5)
    knowns = {(index//size, index%size):known for index,known in enumerate(brut_content) if known!=-1}
    return size, knowns


def __decode_clues(html:str) -> List[int]:
    pattern = r'<div\s*class="cell\s*task\s*task-(?P<side>top|bottom|left|right)[^>]*>\s*(?P<number>[0-9]*)\s*<\/div>'
    top = []
    bottom = []
    left  =[]
    right = []
    for side, value in re.findall(pattern,html):
        v = 0 if value == "" else int(value)
        if side == "top":
            top.append(v)
        elif side == "left":
            left.append(v)
        elif side == "bottom":
            bottom.append(v)
        else:
            assert side == "right"
            right.append(v)
    return top+bottom+left+right
