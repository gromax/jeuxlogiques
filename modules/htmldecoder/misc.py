import re
from playwright.sync_api import sync_playwright
from typing import Any, Callable
from modules.primitives.zones import Zones

def get_html(url:str, locator:str) -> str:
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

def get_node_attr(url:str, locator:str, attr:str) ->str|None:
    """
    url: adresse de la page
    locator: identifiant pour accéder au noeud désiré
    renvoie l'attribut du noeud demandé
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url)
        # attendre que la page soit chargée
        page.wait_for_load_state("networkidle")
        element = page.locator(locator)
        value = element.get_attribute(attr)
        browser.close()
    return value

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

def get_items(text:str, pattern:str, transform:Callable[...,Any])->list[Any]:
    """
    on fournit un pattern qui détecte des morceaux dans le text
    renvoie une liste avec ces morceaux
    """
    return [transform(item) if isinstance(item, str) else transform(*item) for item in re.findall(pattern, text)]


def get_item(html:str, pattern:str, transform:Callable[...,Any]) -> Any:
    match = re.search(pattern, html)
    assert match
    item = match.groups()
    return transform(*item)

ZONE_PATTERN = r'<div[^>]*class="cell selectable([^"]*)"(?:[^>]*)' 
def get_zones(html:str, pattern:str="") -> Zones:
    """
    Cherche les murs dans la grille
    les cases sélectionnées contiendront éventuellement
      br pour border right
      bb pour border bottom
    """
    pattern = pattern or ZONE_PATTERN
    content = []
    for n in re.findall(pattern, html):
        content.append(("br" in n, "bb" in n))
    size = int(len(content)**0.5)
    z = Zones(size, size)
    for index, (wr, wb) in enumerate(content):
        iline = index // size
        icol = index % size
        if not wr:
            z.removeRightWall(iline, icol)
        if not wb:
            z.removeBottomWall(iline, icol)
    return z

def get_list_int(html:str, pattern:str)->list[int]:
    """
    renvoie une list de valeur entière
    typiquement pour les indices sur un bord
    """
    return [
        -1 if v=="" else int(v)
        for v in re.findall(pattern, html)
    ]
