from modules.container.nurikabe import Nurikabe
import modules.htmldecoder.misc as misc

URL = "https://fr.puzzle-nurikabe.com/"
PATTERN = r'<text text-anchor="middle" dy="\.35em" x="([0-9]+)" y="([0-9]+)"[^>]*class="pz-t pz-t-nk"[^>]*>([0-9]+)</text>'

DIMS = {
    "small":2,
    "medium":5,
    "large":10
}

SIZES = {
    "small":10,
    "medium":12,
    "large":15
}

def decode_html(dimension:str)->Nurikabe:
    assert dimension in SIZES, f"Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    size = SIZES[dimension]
    clues_brut = misc.get_items(
        html,
        PATTERN,
        lambda xs,ys,vs:((int(ys)-10)//32, (int(xs)-10)//32, int(vs))
    )
    clues = {(iline, icol):v for iline,icol,v in clues_brut}
    return Nurikabe(size, size, clues)