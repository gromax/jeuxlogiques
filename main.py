import sys
import os
import random

def exec_game(G):
    chaine = sys.argv[2]
    jeu = sys.argv[1]
    if chaine.startswith("http"):
        url = chaine.split(":",1)[1].strip() if ":" in chaine else ""
        grid = G(url=url)
    elif chaine.startswith("file:"):
        size = chaine.split(':')[1]
        filename = f"./grids/{jeu}.{size}.txt"
        assert os.path.exists(filename), f"{filename} n'existe pas."
        with open(filename, 'r', encoding='utf8') as f:
            lines = f.readlines()
            game_id = random.choice(lines).strip()
            grid = G(tatham=game_id)
    else:
        grid = G(tatham=chaine)
    print(grid.tex())

if len(sys.argv) <= 2:
    print("Vous disposez des commandes :")
    print('adjacent "<-- url ou code -->"')
    print('aquarium "<-- url ou code -->"')
    print("bridges <-- url ou code -->")
    print('camping "<-- code -->"')
    print('domino "<-- url ou code -->"')
    print('galaxy <-- url ou code -->')
    print('heyawake <-- url ou code -->')
    print('hitori <-- url ou code -->')
    print("kenken <-- code -->")
    print('loopy <-- url ou code -->')
    print('norinori "<-- url ou code -->"')
    print('nurikabe "<-- url ou code -->"')
    print('palisade <-- code -->')
    print('pearl <-- url ou code -->')
    print("range <-- url ou code -->")
    print("slant <-- url ou code -->")
    print("square <-- url ou code -->")
    print("star <-- url ou code -->")
    print("stitches <-- url ou code -->")
    print('techtonic "<-- code -->"')
    print('thermometres "<-- url ou code -->"')
    print('towers "<-- url ou code -->"')
    print('tracks "<-- code -->"')
    print('undead "<-- code -->"')
    print('unequal "<-- url ou code -->"')
    print('yingyang "<-- url ou code -->"')
    print('--------------')
    print('grid <-- filename -->')
    sys.exit(1)

com = sys.argv[1]
if com == "adjacent":
    from modules.jeux.adjacent import Game
    exec_game(Game)
if com == "aquarium":
    from modules.jeux.aquarium import Game
    exec_game(Game)
elif com == "bridges" or com == "ponts":
    from modules.jeux.bridges import Game
    exec_game(Game)
elif com == "camping":
    from modules.jeux.camping import Camping
    grid = Camping(tatham=sys.argv[2])
    print(grid.tex())
elif com == "domino":
    from modules.jeux.domino import Game
    exec_game(Game)
elif com == "galaxy":
    from modules.jeux.galaxy import Game
    exec_game(Game)
elif com == "heyawake":
    from modules.jeux.heyawake import Game
    exec_game(Game)
elif com == "hitori":
    from modules.jeux.hitori import Game
    exec_game(Game)
elif com == "kenken":
    from modules.jeux.kenken import Kenken
    k = Kenken(tatham = sys.argv[2])
    print(k.tex())
elif com == "loopy":
    from modules.jeux.loopy import Game
    exec_game(Game)
elif com == "norinori":
    from modules.jeux.norinori import Game
    exec_game(Game)
elif com == "nurikabe":
    from modules.jeux.nurikabe import Game
    exec_game(Game)
elif com == "palisade":
    from modules.jeux.palisade import Palisade
    grid = Palisade(tatham = sys.argv[2])
    print(grid.tex())
elif com == "pearl":
    from modules.jeux.pearl import Game
    exec_game(Game)
elif com == "range":
    from modules.jeux.range import Game
    exec_game(Game)
elif com == "slant":
    from modules.jeux.slant import Game
    exec_game(Game)
elif com == "square":
    from modules.jeux.square import Game
    exec_game(Game)
elif com == "star":
    from modules.jeux.star import Game
    exec_game(Game)
elif com == "stitches":
    from modules.jeux.stitches import Game
    exec_game(Game)
elif com == "techtonic":
    from modules.jeux.techtonic import Techtonic
    t = Techtonic(tatham=sys.argv[2])
    print(t.tex())
elif com == "thermometres":
    from modules.jeux.thermometres import Game
    exec_game(Game)
elif com == "towers":
    from modules.jeux.towers import Game
    exec_game(Game)
elif com == "tracks":
    from modules.jeux.tracks import Game
    chaine = sys.argv[2]
    grid = Game(tatham = chaine)
    print(grid.tex())
elif com == "undead":
    from modules.jeux.undead import Undead
    u = Undead(tatham=sys.argv[2])
    print(u.tex())
elif com == "unequal":
    from modules.jeux.unequal import Game
    exec_game(Game)
elif com == "yingyang":
    from modules.jeux.yingyang import Game
    exec_game(Game)
elif com == "grid":
    from modules.primitives.zones import Zones
    filename = sys.argv[2]
    with open(filename, 'r') as f:
        lines = f.read()
    print(Zones.tag_to_id(lines))


else:
    print(f"Commande inconnue")
    sys.exit(1)

