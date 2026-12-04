"""
Décodeur pour le site https://fr.puzzle-stitches.com/
"""

import re
from playwright.sync_api import sync_playwright
from modules.container.stitches import Data
from modules.primitives.zones import Zones

URL = "https://fr.puzzle-stitches.com/"

def decode_html(url_complement:str) -> Data:
    """
    Décodeur pour le site https://fr.puzzle-stitches.com/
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
    return Data(__decode_zones(html), __decode_clues(html))

def __decode_zones(html:str) -> Zones:
    """
    Décode le code html pour extraire le jeu
    """
    pattern = r'<div[^>]*class="cell\sselectable([^"]*)"(?:[^>]*)'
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

def __decode_clues(html:str)->list[int]:
    pattern_v = r'<div class="cell task v"[^>]*>([0-9]*)<'
    values = []
    for v in re.findall(pattern_v, html):
        if v == "":
            values.append(-1)
        else:
            values.append(int(v))
    pattern_h = r'<div class="cell task h"[^>]*>([0-9]*)<'
    for v in re.findall(pattern_h, html):
        if v == "":
            values.append(-1)
        else:
            values.append(int(v))
    return values
    
