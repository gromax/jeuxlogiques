from modules.container.galaxy import Galaxy
import modules.htmldecoder.misc as misc
import re

URL = "https://fr.puzzle-galaxies.com/"
PATTERN_STAR = r'.*<path class="pz-s-star-ring"[^>]*d="([^"]*)"[^>]*></path>'

DIMS = {
    "small":2,
    "medium":4,
    "large":6
}

SIZES = {
    "small":7,
    "medium":10,
    "large":15
}


def decode_html(dimension:str) -> Galaxy:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    size = SIZES[dimension]

    m = re.match(PATTERN_STAR, html)
    assert m is not None
    path = m.group(1)

    stars:list[tuple[int,int]] = []
    for i, (xs,ys) in enumerate(re.findall(r'M([0-9]+(?:\.[0-9]+)?) ([0-9]+(?:\.[0-9]+)?)', path)):
        # il faut ignorer un coup sur 2 car il y a 2 symboles par étoile
        if i%2 == 1:
            continue
        x = int(2*(float(xs)-15))//29
        y = int(2*(float(ys)-21.5))//29
        stars.append((y,x))
    stars.sort()
    return Galaxy(size,size, stars)