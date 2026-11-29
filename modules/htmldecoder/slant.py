"""
Décodeur pour le site https://fr.puzzle-slant.com/
"""

import re
from playwright.sync_api import sync_playwright
from modules.container.slant import Data
from modules.primitives.types import PAIRE

URL = "https://fr.puzzle-slant.com/"

def decode_html(url_complement:str) -> Data:
    """
    Décodeur pour le site https://fr.puzzle-slant.com/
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

def __decode(html:str) -> Data:
    """
    Décode le code html pour extraire le jeu
    """
    # détection de la taille
    # exemple : <div tabindex="-1" class="cell selectable cell-off" style="top: 96px; left: 3px; width: 30px; height: 30px;"></div>
    pattern = r'<div[^>]*class="cell\s*selectable[^>]*>'
    size2  = len([True for _ in re.findall(pattern, html)])
    size = int(size2**0.5)
    # détection des ilots
    # exemple : <div class="task" style="top: -8px; left: 85px;">1</div>
    pattern = r'<div\s*class="task" style="top: (-?[0-9]*)px; left: (-?[0-9]*)px;">([0-4])<\/div>'
    clues:dict[PAIRE, int] = {}
    for (top_str, left_str, value) in re.findall(pattern, html):
        top_pixels = int(top_str)
        iline = (top_pixels + 8)//31
        left_pixels = int(left_str)
        icol = (left_pixels+8)//31
        clues[iline,icol] = int(value)
    return Data(size, size, clues)
