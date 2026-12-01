"""
Décodeur pour le site fr.puzzle-square-jam.com
"""

import re
from playwright.sync_api import sync_playwright
from modules.container.square import Data
from modules.primitives.types import PAIRE


URL = "https://fr.puzzle-square-jam.com/"

def decode_html(url_complement:str) -> Data:
    """
    Décodeur pour le site https://fr.puzzle-square-jam.com/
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
    knowns = __decode_knowns(html)
    size = __decode_size(html)
    assert size > 0
    return Data(size, knowns)


def __decode_knowns(html:str) -> dict[PAIRE, int]:
    """
    Décode le code html pour extraire le jeu
    """
    # <text text-anchor="middle" dy=".35em" x="53.5" y="23.5" font-size="18" class="pz-t">1</text>
    pattern = r'<text text-anchor="middle" dy=".35em" x="([0-9]*(?:.[0-9]*)?)" y="([0-9]*(?:.[0-9]*)?)" font-size="18" class="pz-t">([1-9]?)<\/text>'
    knowns:dict[PAIRE,int] = {}
    for (x_str, y_str, v_str) in re.findall(pattern, html):
        v = int(v_str)
        x = int(round(float(x_str)-23.5,0))//30
        y = int(round(float(y_str)-23.5,0))//30
        knowns[y,x] = v
    return knowns

def __decode_size(html:str) -> int:
    # <div class="pz-overlay" style="position: absolute; left: 0px; top: 0px; pointer-events: none; width: 257px; height: 257px;"></div>
    pattern = r'<div class="pz-overlay" style="position: absolute; left: 0px; top: 0px; pointer-events: none; width: ([0-9]+)px; height: ([0-9]+)px;"><\/div>'
    for (w_str, h_str) in re.findall(pattern, html):
        w = int(w_str)//30
        h = int(h_str)//30
        assert w == h
        return w
    return -1

