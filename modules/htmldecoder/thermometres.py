from modules.container.thermometres import Thermometres
from modules.primitives.direction import Direction
from modules.primitives.types import TuPAIRES as THERMO
import modules.htmldecoder.misc as misc
import re

CONNEXIONS:dict[str, list[Direction]] = {
    'start': [Direction.UP],
    'end': [Direction.UP],
    'straight':[Direction.UP, Direction.DOWN],
    'curve':[Direction.UP, Direction.RIGHT]
}

"""
passe en svg
pour les clues, c'est semblable à du aquarium, avec th à la place de aq
sinon pour les tehrmos, il faut chercher ce nœud
<path class="pz-s-th-glass pz-stroke" d="M57 212L57 181L57 150L57 119L57 88L57 57L88 57L88 88L88 119L88 150L88 153.2M150 88L150 57L119 57L119 88L119 91.2M212 57L181 57L181 88L181 119L181 150L181 181L150 181L146.8 181M212 88L212 119L212 150L212 153.2M88 212L88 181L119 181L119 150L119 119L119 115.8M150 119L150 150L150 153.2M212 181L212 212L181 212L177.8 212M119 212L150 212L153.2 212" shape-rendering="geometricPrecision" stroke-width="12.8"></path>
offset = 57
step = 31
chemin formé d'un point de départ avec Mx y suivi de lignes avec Lx y qui ne font jamais qu'une case à chaque fois
"""



URL = "https://fr.puzzle-thermometers.com/"
DIMS = {
    "small":3,
    "medium":5
}

SIZES = {
    "small":6,
    "medium":10

}

PATTERN_THERMOS = r'.*<path class="pz-s-th-glass pz-stroke"[^>]*d="([^"]*)"[^>]*></path>'
PATTERN_CLUE = r'<text text-anchor="[^"]*" dy="\.35em" x="([0-9]+(?:\.[0-9]+)?)" y="([0-9]+(?:\.[0-9]+)?)"[^>]*class="pz-t pz-t-th-clue"[^>]*>([0-9]+)<\/text>'

def decode_html(dimension:str) -> Thermometres:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    size = SIZES[dimension]
    html = misc.get_html(url, "#game")
    clues_brut = misc.get_items(
        html,
        PATTERN_CLUE,
        lambda xs,ys,v: (int(float(ys)-57)//31,int(float(xs)-57)//31, int(v))
    )

    clues_top = [-1]*size
    clues_left = [-1]*size
    for iline,icol,v in clues_brut:
        if iline < 0:
            clues_top[icol] = v
        else:
            clues_left[iline] = v

    m_path = re.match(PATTERN_THERMOS, html)
    assert m_path is not None
    path = m_path.group(1)
    thermos:list[THERMO] = []
    for thermo_str in re.findall(r'M(?:[0-9]+(?:\.[0-9]+)?) (?:[0-9]+(?:\.[0-9]+)?)(?:L(?:[0-9]+(?:\.[0-9]+)?) (?:[0-9]+(?:\.[0-9]+)?))*', path):
        thermo:list[tuple[int,int]] = []
        for xs, ys in re.findall(r'(?:M|L)([0-9]+(?:\.[0-9]+)?) ([0-9]+(?:\.[0-9]+)?)', thermo_str):
            iline = int(float(ys) - 57)//31
            icol = int(float(xs) - 57)//31
            thermo.append((iline,icol))
        # le dernier ne compte pas
        thermo.pop()
        thermos.append(tuple(thermo))

    return Thermometres(size, size, tuple(thermos), clues_top + clues_left)
