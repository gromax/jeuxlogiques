import re
from playwright.sync_api import sync_playwright, Locator
from typing import Any, Callable
from modules.primitives.zones import Zones

def get_html(url:str, locator:str) -> str:
    """
    url: adresse de la page
    locator: identifiant pour accéder au noeud désiré
    renvoie le contenu texte
    """
    return get_content(url, locator, lambda node:node.inner_html())


def get_content(url:str, locator:str, fct:Callable[[Locator],Any])->Any:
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
        return fct(page.locator(locator))

def get_node_attr(url:str, locator:str, attr:str) ->str|None:
    """
    url: adresse de la page
    locator: identifiant pour accéder au noeud désiré
    renvoie l'attribut du noeud demandé
    """
    return get_content(url, locator, lambda node:node.get_attribute(attr))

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

def svg_path_to_coords(path:str, **options)->list[list[tuple[int,int]]]:
    assert set(options)<= {"x_offset", "y_offset", "x_step", "y_step"}
    x_step = int(options.get("x_step", 31))
    y_step = int(options.get("y_step", 31))
    x_offset = float(options.get("x_offset", 9.5))
    y_offset = float(options.get("y_offset", 9.5))
    pattern = r'M([0-9]*(?:.[0-9]+)?) ([0-9]*(?:.[0-9]+)?)((?:\s*(?:v|h)\s*[0-9]+)+)'
    out = []
    for (x_str,y_str,move_str) in re.findall(pattern, path):
        x = int(float(x_str)-x_offset)//x_step
        y = int(float(y_str)-y_offset)//y_step
        sub_path:list[tuple[int,int]] = [(y,x)] # ligne colonne
        for (dir, amount_str) in re.findall(r'(v|h)\s*([0-9]+)', move_str):
            amount = int(amount_str)
            if dir == "v":
                sub_path.append((amount//y_step, 0))
            else:
                sub_path.append((0,amount//x_step))
        out.append(sub_path)
    return out


def get_path(html:str, width:int, height:int, **options) -> Zones:
    """
    html:contenu du fichier html
    options:
      pattern, si on en veut un autre
      step, pour la taille des cases
      offset, pour la position du 0
    renvoie le découpage en zone correspondant
    """
    PATTERN = r'.*<g class="pz-l-edge-given"[^>]*><path [^>]*d="([^"]*)"[^>]*></path></g>'
    assert set(options) <= {"pattern", "offset", "step"}
    step = int(options.get("step", 31))
    offset = float(options.get("offset", 9.5))
    pattern = options.get("pattern", PATTERN)
    m = re.match(pattern, html)
    assert m
    path = m.group(1)
    options = {
        "x_offset": offset,
        "y_offset": offset,
        "x_step": step,
        "y_step":step
    }
    coords = svg_path_to_coords(path, **options)
    return Zones.from_path(width, height, coords)
