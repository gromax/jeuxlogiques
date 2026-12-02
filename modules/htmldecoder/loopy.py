"""
Décodeur pour le site https://fr.puzzle-loop.com/
"""

import re
from typing import List
from playwright.sync_api import sync_playwright
from modules.container.loopy import Data
from modules.primitives.types import PAIRE

URL = "https://fr.puzzle-loop.com/"

def decode_html(url_complement:str) -> Data:
    """
    Décodeur pour le site https://fr.puzzle-loop.com/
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
    content_list = __decode(html)
    size = int(len(content_list)**0.5)
    clues:dict[PAIRE,int] = {}
    for i, v in enumerate(content_list):
        iline = i//size
        icol = i%size
        if v >= 0:
            clues[iline,icol] = v
    return Data(size, size, clues)

def __decode(html:str) -> List[int]:
    """
    Décode le code html pour extraire le jeu
    """
    #<div class="loop-task-cell" style="position: absolute; top: [0-9]+px; left: [0-9]+px; width: 20px; height: 20px;">([0-9]*)<\/div>
    pattern = r'<div class="loop-task-cell" style="position: absolute; top: [0-9]+px; left: [0-9]+px; width: 20px; height: 20px;">([0-4]?)<\/div>'
    content = []
    for node in re.findall(pattern, html):
        if node == "":
            content.append(-1)
        else:
            content.append(int(node))
    return content
