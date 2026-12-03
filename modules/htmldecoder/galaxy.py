"""
Décodeur pour le site fr.puzzle-galaxies.com
"""

import re
from playwright.sync_api import sync_playwright
from modules.container.galaxy import Data
from modules.primitives.types import PAIRE

URL = "https://fr.puzzle-galaxies.com/"

def decode_html(url_complement:str) -> Data:
    """
    Décodeur pour le site https://fr.puzzle-galaxies.com/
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
    size = __decode_size(html)
    stars = __decode_stars(html)
    return Data(size, size, stars)


def __decode_size(html:str) -> int:
    """
    Décode le code html pour extraire le jeu
    """
    # <div class="loop-task-cell" style="position: absolute; top: 2px; left: 2px; width: 29px; height: 29px;"></div>
    pattern = r'<div class="loop-task-cell"'
    items = [True for item in re.findall(pattern, html)]
    return int(len(items)**0.5)


def __decode_stars(html:str) -> list[PAIRE]:
    # <div class="loop-dot dot-white" tabindex="-1" style="position: absolute; top: 28.5px; left: 72px;"></div>
    pattern = r'<div class="loop-dot dot-white" tabindex="-1" style="position: absolute; top: ([0-9]*(?:.5)?)px; left: ([0-9]*(?:.5)?)px;"></div>'
    positions:list[PAIRE] = []
    for (top_str, left_str) in re.findall(pattern,html):
        iline = int((float(top_str)-14)/14.5)
        icol = int((float(left_str)-14)/14.5)
        positions.append((iline,icol))
    return positions
