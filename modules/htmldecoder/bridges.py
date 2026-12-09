"""
Décodeur pour le site fr.puzzle-bridges.com
"""

import re
from playwright.sync_api import sync_playwright
from modules.container.bridges import Bridges
from modules.primitives.types import PAIRE

URL = "https://fr.puzzle-bridges.com/"

def decode_html(url_complement:str) -> Bridges:
    """
    Décodeur pour le site https://fr.puzzle-bridges.com/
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

    
def __decode( html:str) -> Bridges:
    knowns = __decode_knowns(html)
    width = max(col for (_, col) in knowns) + 1
    height = max(line for (line, _) in knowns) + 1
    islands = [(line*width+col, v) for (line,col),v in knowns.items()]
    return Bridges(width, height, islands, 2)

def __decode_knowns(html:str) -> dict[PAIRE, int]:
    """
    Décode le code html pour extraire le jeu
    """
    # <div class="bridges-task-cell selectable" tabindex="-1" style="position: absolute; top: 0px; left: 0px; width: 16px; height: 16px;">1<div class="dots dots-top dots-na" style="position: absolute; top: -2px; left: 7px; width: 9px; height: 3px;"><i class="d1"></i><i class="d2"></i><i class="d3"></i></div><div class="dots dots-left dots-na" style="position: absolute; top: 7px; left: -1px; width: 3px; height: 9px;"><i class="d1"></i><i class="d2"></i><i class="d3"></i></div><div class="dots dots-bottom dots-na" style="position: absolute; top: 15px; left: 7px; width: 9px; height: 3px;"><i class="d1"></i><i class="d2"></i><i class="d3"></i></div><div class="dots dots-right dots0" style="position: absolute; top: 7px; left: 15px; width: 3px; height: 9px;"><i class="d1"></i><i class="d2"></i><i class="d3"></i></div></div>
    pattern = r'<div class="bridges-task-cell selectable" tabindex="-1" style="position: absolute; top: ([0-9]+)px; left: ([0-9]+)px; width: 16px; height: 16px;">([1-8])<div'
    knowns:dict[PAIRE,int] = {}
    for (y_str, x_str, v_str) in re.findall(pattern, html):
        v = int(v_str)
        x = int(round(float(x_str),0))//18
        y = int(round(float(y_str)-23.5,0))//18
        knowns[y,x] = v
    return knowns


