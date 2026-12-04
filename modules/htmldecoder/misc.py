import re
from playwright.sync_api import sync_playwright

def get_content(url:str, locator:str) -> str:
    """
    url: adresse de la page
    locator: identifiant pour accéder au noeud désiré
    renvoie le contenu texte
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        # attendre que la page soit chargée
        page.wait_for_load_state("networkidle")
        content = page.locator(locator).inner_html()
        browser.close()
    return content


def clues_to_dict(text:str, pattern:str, width:int, **options) -> dict[tuple[int,int], int]:
    """
    recherche un schéma dans un texte pour identifier les clues
    """
    assert set(options) <= {"default"}
    setdefault = "default" in options
    default = int(options.get("default",0))
    out:dict[tuple[int,int], int] = {}
    for i, v_str in enumerate(re.findall(pattern, text)):
        try:
            v = int(v_str)
            out[i//width, i%width] = v
        except (ValueError, TypeError):
            if setdefault:
                out[i//width, i%width] = default
    return out

def get_size(text:str, pattern:str)->int:
    """
    recherche la taille d'une grille en cherchant le nombre d'occurence d'un motif
    suppose une grille carrée
    """
    return int(len([True for _ in re.findall(pattern, text)])**.5)