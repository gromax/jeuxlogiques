import re
from playwright.sync_api import sync_playwright
from modules.container.yingyang import YingYang

URL = "https://fr.puzzle-yin-yang.com/"

DIMS = {
    "easy":4,
    "medium":5
}

def decode_html(dimension:str) -> YingYang:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)

        # attendre que la page soit chargée
        page.wait_for_load_state("networkidle")

        html = page.content()

        browser.close()
    content = __decode(html)
    size = int(len(content)**0.5)
    clues = {}
    for i, v in enumerate(content):
        iline = i//size
        icol = i%size
        if v == 1:
            clues[iline,icol] = True
        elif v == -1:
            clues[iline,icol] = False
    return YingYang(size, size, clues)
    
def __decode(html:str) -> list[int]:
    """
    Décode le code html pour extraire le jeu
    """
    pattern = r'<div[^>]*class="(task-)?cell\s([^"]*)"'
    content = []
    for _, b in re.findall(pattern, html):
        if "selectable" in b:
            content.append(0)
        elif "0" in b:
            content.append(1)                
        else:
            content.append(-1)
    return content


