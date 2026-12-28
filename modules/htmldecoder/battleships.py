from modules.container.battleships import Battleships, BattlePart
import modules.htmldecoder.misc as misc
from bs4 import BeautifulSoup

import re

URL = "https://fr.puzzle-battleships.com/"

DIMS = {
    "small":2,
    "medium":4,
    "large":6
}

SIZES = {
    "small":8,
    "medium":10,
    "large":15
}

def decode_html(dimension:str) -> Battleships:
    assert dimension in DIMS, f"Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    #with open("temp.txt", 'r', encoding='utf8') as f:
    #    html = f.read()
    soup = BeautifulSoup(html, "html.parser")
    size = SIZES[dimension]

    # indices latéraux
    clues_brut = {}
    for node in soup.find_all("text", class_ = "pz-t pz-t-bs-clue pz-clue"):
        x = (int(float(str(node.get("x") or 0)))-59)//31
        y = (int(float(str(node.get("y") or 0))) -59)//31
        value = int(node.get_text(strip=True))
        if x is None or y is None:
            continue
        clues_brut[y,x] = value
    clues_top = [-1]*size
    clues_left = [-1]*size
    for (iline,icol),v in clues_brut.items():
        if iline < 0:
            clues_top[icol] = v
        else:
            clues_left[iline] = v
    clues = clues_top + clues_left

    # bateaux à placer
    path = soup.find("path", class_ = "pz-s-bs-box")
    if not path:
        raise ValueError("Bateaux dispos non trouvés.")
    d_str = str(path.get("d") or "")
    parts = [(int(x_str), int(y_str)) for x_str,y_str  in re.findall(r'M([0-9]+) ([0-9]+)',  d_str)]
    # on n'en veut qu'une sur 4
    y_bruts = [y for _, y in parts[::4]]
    my = min(y_bruts)
    My = max(y_bruts)
    size_max = (My-my)//31+1 # taille max
    ships = tuple([size_max-(y-my)//31 for y in y_bruts])

    # recherche des indices
    # on commence pas les dots des water
    knowns:dict[tuple[int,int], BattlePart] = {}
    g = soup.find("g", class_="pz-s-bs-dot")
    if g:
        paths = g.find_all("path")
        coordinates = "".join(str(path.get("d") or "") for path in paths)
        for (x_str, y_str) in re.findall(r'M([0-9]*(?:\.[0-9]+)?) ([0-9]*(?:\.[0-9]+)?)a', coordinates):
            x = int(float(x_str)-59)//31
            y = int(float(y_str)-59)//31
            knowns[y,x] = BattlePart.WATER

    g = soup.find("g", class_="pz-s-bs-ship")
    D = 12.5 if dimension=='large' else 14
    dD = int(2*D)
    if g:
        paths = g.find_all("path")
        coordinates = "".join(str(path.get("d") or "") for path in paths)
        for (x_str, y_str, draw_str) in re.findall(r'M([0-9]*(?:\.[0-9]+)?) ([0-9]*(?:\.[0-9]+)?)([a-z][^M]*)', coordinates):
            x = int(float(x_str))
            y = int(float(y_str))
            if draw_str == f"h{D-1}a{D} {D} 0 0 1 0 {dD}h-{D-1}a1 1 0 0 1 -1 -1v-{dD-2}a1 1 0 0 1 1 -1z":
                y += D
                x += D-1 
                part = BattlePart.LEFT
            elif draw_str == f"a{D} {D} 0 0 1 {D} {D}v{D-1}a1 1 0 0 1 -1 1h-{dD-2}a1 1 0 0 1 -1 -1v-{D-1}a{D} {D} 0 0 1 {D} -{D}z":
                y += D
                part = BattlePart.DOWN
            elif draw_str == f"a{D} {D} 0 0 1 0 {dD}a{D} {D} 0 0 1 0 -{dD}z":
                y += D
                part = BattlePart.SINGLE
            elif draw_str == f"h{D-1}a1 1 0 0 1 1 1v{dD-2}a1 1 0 0 1 -1 1h-{D-1}a{D} {D} 0 0 1 0 -{dD}z":
                y += D
                part = BattlePart.RIGHT
            elif draw_str == f"h{dD-2}a1 1 0 0 1 1 1v{dD-2}a1 1 0 0 1 -1 1h-{dD-2}a1 1 0 0 1 -1 -1v-{dD-2}a1 1 0 0 1 1 -1z":
                x += D-1
                y += D-1
                part = BattlePart.MIDDLE
            elif draw_str == f"h{dD-2}a1 1 0 0 1 1 1v{D-1}a{D} {D} 0 0 1 -{dD} 0v-{D-1}a1 1 0 0 1 1 -1z":
                x += D-1
                y += D-1 
                part = BattlePart.UP
            else:
                raise ValueError(f"Racherche de parties de bateauxn cas inconnu : {draw_str}")
            x = (x-59)//31
            y = (y-59)//31
            knowns[int(y),int(x)] = part

    return Battleships(size, size, ships, tuple(clues), knowns)


