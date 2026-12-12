import re
from playwright.sync_api import sync_playwright
from modules.container.towers import Towers
from modules.primitives.types import PAIRE
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-skyscrapers.com/"

DIMS = {
    "easy":3,
    "medium":4,
    "hard":5
}

PATTERN_KNOWNS = r'<div\s*class="cell\s*selectable"[^>]*>[^<]*<div[^>]*>([0-9]*)<'
PATTERN_CLUES = r'<div\s*class="cell\s*task\s*task-(?P<side>top|bottom|left|right)[^>]*>\s*(?P<number>[0-9]*)\s*<\/div>'

def decode_html(dimension:str) -> Towers:
    assert dimension in DIMS, f"Difficulté/Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    brut_content = misc.get_items(
        html,
        PATTERN_KNOWNS,
        lambda v: int(v) if v.strip() != "" else -1
    )
    size = int(len(brut_content)**0.5)
    knowns = {(index//size, index%size):known for index,known in enumerate(brut_content) if known!=-1}
    
    clues_brut = misc.get_items(
        html,
        PATTERN_CLUES,
        lambda side, value: (side, 0 if value == "" else int(value))
    )
    top = [value for side, value in clues_brut if side == "top"]
    left = [value for side, value in clues_brut if side == "left"]
    bottom = [value for side, value in clues_brut if side == "bottom"]
    right = [value for side, value in clues_brut if side == "right"]
    clues = top+bottom+left+right
    return Towers(size, tuple(clues), knowns)
