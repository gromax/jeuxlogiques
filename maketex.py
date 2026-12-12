import sys
import os.path
import re
from random import choice
import modules.jeux.selecteur as selector


DISP_GRIDS = {}
SELECTED_GRIDS = {}
FOLDER = "./files/"
MAX_TRY = 100

def get_grid_content(filename):
    full_filename = './grids/'+filename+'.txt'
    if not os.path.isfile(full_filename):
        return None
    with open(full_filename, 'r', encoding='utf8') as f:
        lines = [line.strip() for line in f.readlines()]
    return lines

def replacement_fct(match:re.Match[str])->str:
    grid = match.group(1)
    m_title = re.match(r'title\s*=\s*"([^"]*)"', grid)
    options = {}
    if m_title:
        options["title"] = m_title.group(1)

    m_width = re.match(r'width\s*=\s"([0-9]+(?:\.[0-9]+)?)', grid)
    if m_width:
        try:
            options["width"] = float(m_width.group(1))
        except:
            print(f"Valeur de width incorrecte dans {grid}")

    m_name = re.match(r'\s*([a-z]+\.[a-z]+)', grid)
    if not m_name:
        return match.group(0)
    name = m_name.group(1)
    if name not in SELECTED_GRIDS:
        grids_list = get_grid_content(name)
        if grids_list is None:
            print(f"rien trouvé pour {name}")
            return match.group(0)
        SELECTED_GRIDS[name] = []
        DISP_GRIDS[name] = grids_list
    game_id = choice(DISP_GRIDS[name])
    count = 0
    while game_id in SELECTED_GRIDS[name] and count<MAX_TRY:
        game_id = choice(DISP_GRIDS[name])
        count += 1
    if game_id in SELECTED_GRIDS[name]:
        # échec
        print(f"Échec lors du traitement {name}")
        return match.group(0)
    game_name = name.split('.')[0]
    try:
        G = selector.select(game_name)
    except:
        print(f"Jeu {game_name} introuvable")
        return match.group(0)
    grid = G(tatham=game_id)
    try:
        tex = grid.tex(**options)
    except:
        print(f"Échec du tex avec {grid.data.full_game_id}")
        return match.group(0)
    return tex + '\n'




if len(sys.argv) <= 1:
    print("Vous devez préciser un nom de fichier (sans inc)")
    sys.exit(1)

filename = sys.argv[1]
if not os.path.isfile(FOLDER+filename):
    print(f"{filename} n'est pas un nom de fichier valide.")
    sys.exit(1)

with open(FOLDER+filename, 'r', encoding='utf8') as f:
    text = f.read()

# recherche des items
PATTERN = r'%%([^\n]*)\n'
new_text =  re.sub(PATTERN, replacement_fct, text)

basename, ext = os.path.splitext(filename)
for i in range(100):
    destname = f"{FOLDER}{basename}{i:02d}{ext}"
    if os.path.isfile(destname):
        continue
    with open(destname,'w',encoding='utf8') as f:
        f.write(new_text)
    print(f"Le fichier {destname} a été créé.")
    sys.exit(0)
print("Échec de la création de fichier")
