from modules.container.thermometres import Thermometres
from modules.primitives.direction import Direction
from modules.primitives.types import TuPAIRES as THERMO
import modules.htmldecoder.misc as misc

CONNEXIONS:dict[str, list[Direction]] = {
    'start': [Direction.UP],
    'end': [Direction.UP],
    'straight':[Direction.UP, Direction.DOWN],
    'curve':[Direction.UP, Direction.RIGHT]
}


URL = "https://fr.puzzle-thermometers.com/"
DIMS = {
    "small":3,
    "medium":5
}

PATTERN_THERMOS = r'<div[^>]*class="cell\s*selectable\s*(?P<rotate>(?:\sr[1-3])?) (?P<type>(?:start)|(?:end)|(?:straight)|(?:curve)) [^>]*top:(?P<top>\s*[0-9]*)px[^>]*left:(?P<left>\s*[0-9]*)px'
PATTERN_CLUES = r'<div[^>]*class="cell\s*task\s*(?:v|h)[^>]*>([0-9]*)<'

def decode_html(dimension:str) -> Thermometres:
    assert dimension in DIMS, f"Difficulté / Taille : choisir parmi [{",".join(DIMS.keys())}]"
    url = URL + f"?size={DIMS[dimension]}"
    html = misc.get_html(url, "#game")
    size, thermos = __decode_thermos(html)


    clues = misc.get_items(
        html,
        PATTERN_CLUES,
        lambda item:int(item)
    )

    return Thermometres(size, size, thermos, clues)

def __decode_thermos(html:str) -> tuple[int, tuple[THERMO,...]]:
    """
    Décode le code html pour extraire le jeu
    """
    # morceaux de thermo
    brut_content = misc.get_items(
        html,
        PATTERN_THERMOS,
        lambda r, t, top, left:(0 if r == "" else int(r[-1]), t, int(top), int(left))
    )
    brut_content.sort(key= lambda item: item[2:])
    size = int(len(brut_content)**0.5)
    content = {(index//size,index%size): brut_content[index][:2] for index in range(size**2)}
    starts = [(i,j) for (i,j) in content if content[i,j][1] == "start"]
    
    thermos:list[THERMO] = []
    for starti, startj in starts:
        thermo = [(starti,startj)]
        while content[thermo[-1]][1] != "end":
            i,j = thermo[-1]
            r, t = content[i,j]
            conns:list[Direction] = CONNEXIONS[t]
            for _ in range(r):
                conns = [c.rotate_right() for c in conns]
            neighbors:list[tuple[int,int]] = [
                (i+di, j+dj) for (di,dj) in [c.delta() for c in conns] if (i+di,j+dj) not in thermo
            ]
            assert len(neighbors) == 1
            thermo.append(neighbors[0])
        thermos.append(tuple(thermo))
    return size, tuple(thermos)
