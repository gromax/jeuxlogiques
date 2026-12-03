"""
Décodeur pour le site https://fr.puzzle-star-battle.com/
"""

import re
from playwright.sync_api import sync_playwright
from modules.container.star import Data
from modules.primitives.zones import Zones

URL = "https://fr.puzzle-star-battle.com/"

STARS = {
    1:1,
    15:1, # facile
    2:1,
    3:1,
    4:1,
    17:2, # facile
    5:2,
    6:2,
    18:3,
    7:3,
    8:3
}

def decode_html(url_complement:str) -> Data:
    """
    Décodeur pour le site https://fr.puzzle-star-battle.com/
    """
    url = URL if url_complement == "" else URL + f"?size={url_complement}"
    spz = 1
    if (url_complement):
        spz = STARS.get(int(url_complement),1)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        # attendre que la page soit chargée
        page.wait_for_load_state("networkidle")
        html = page.content()
        browser.close()
    return Data(__decode_zones(html), spz)

def __decode_zones(html:str) -> Zones:
    """
    Décode le code html pour extraire le jeu
    """
    pattern = r'<div[^>]*class="cell selectable([^"]*)"(?:[^>]*)'
    content = []
    for n in re.findall(pattern, html):
        content.append(("br" in n, "bb" in n))
    s = int(len(content)**0.5)
    z = Zones(s, s)
    for index, (wr, wb) in enumerate(content):
        iline = index // s
        icol = index % s
        if not wr:
            z.removeRightWall(iline, icol)
        if not wb:
            z.removeBottomWall(iline, icol)
    return z
