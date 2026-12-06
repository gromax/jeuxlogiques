import sys
from tqdm import tqdm 

REPEAT = 10

def exec_game(decodeur):
    chaine = sys.argv[2]
    name = sys.argv[1]
    if len(sys.argv) == 4:
        number = int(sys.argv[3])
    else:
        number = REPEAT
    with open(f"./grids/{name}.{chaine}.txt", "a", encoding="utf8") as f:
        for _ in tqdm(range(number)):
            data = decodeur(chaine)
            f.write(data.game_id + "\n")

if len(sys.argv) <= 2:
    print("Vous disposez des commandes :")
    print('adjacent "<-- size -->"')
    print('aquarium "<-- size -->"')
    print("bridges <-- size -->")
    print('camping "<-- size -->"')
    print('domino <-- size -->')
    print('galaxy <-- size -->')
    print('heyawake <-- size -->')
    print('hitori <-- size -->')
    print("kenken <-- size -->")
    print('loopy <-- size -->')
    print('norinori "<-- size -->"')
    print('nurikabe "<-- size -->"')
    print('palisade <-- size -->')
    print('pearl <-- size -->')
    print('range <-- size -->')
    print("slant <-- size -->")
    print("square <-- size -->")
    print("stitches <-- size -->")
    print('techtonic "<-- sizecode -->"')
    print('thermometres "<-- size -->"')
    print('towers "<-- size -->"')
    print('tracks "<-- size -->"')
    print('undead "<-- size -->"')
    print('unequal "<-- size -->"')
    print('yingyang "<-- size -->"')
    sys.exit(1)

com = sys.argv[1]
if com == "adjacent":
    from modules.htmldecoder.adjacent import decode_html
    exec_game(decode_html)
if com == "aquarium":
    from modules.htmldecoder.aquarium import decode_html
    exec_game(decode_html)
elif com == "bridges" or com == "ponts":
    from modules.htmldecoder.bridges import decode_html
    exec_game(decode_html)
elif com == "camping":
    raise ValueError("Pas encore disponible pour extract")
    from modules.jeux.camping import Camping
elif com == "domino":
    from modules.htmldecoder.domino import decode_html
    exec_game(decode_html)
elif com == "galaxy":
    from modules.htmldecoder.galaxy import decode_html
    exec_game(decode_html)
elif com == "heyawake":
    from modules.htmldecoder.heyawake import decode_html
    exec_game(decode_html)
elif com == "hitori":
    from modules.htmldecoder.hitori import decode_html
    exec_game(decode_html)
elif com == "kenken":
    raise ValueError("Pas encore disponible pour extract")
    from modules.jeux.kenken import Kenken
elif com == "loopy":
    from modules.htmldecoder.loopy import decode_html
    exec_game(decode_html)
elif com == "norinori":
    from modules.htmldecoder.norinori import decode_html
    exec_game(decode_html)
elif com == "nurikabe":
    from modules.htmldecoder.nurikabe import decode_html
    exec_game(decode_html)
elif com == "palisade":
    raise ValueError("Pas encore disponible pour extract")
    from modules.jeux.palisade import Palisade
elif com == "pearl":
    from modules.htmldecoder.pearl import decode_html
    exec_game(decode_html)
elif com == "range":
    from modules.htmldecoder.range import decode_html
    exec_game(decode_html)
elif com == "slant":
    from modules.htmldecoder.slant import decode_html
    exec_game(decode_html)
elif com == "square":
    from modules.htmldecoder.square import decode_html
    exec_game(decode_html)
elif com == "star":
    from modules.htmldecoder.star import decode_html
    exec_game(decode_html)
elif com == "stitches":
    from modules.htmldecoder.stitches import decode_html
    exec_game(decode_html)
elif com == "techtonic":
    raise ValueError("Pas encore disponible pour extract")
    from modules.jeux.techtonic import Techtonic
elif com == "thermometres":
    from modules.htmldecoder.thermometres import decode_html
    exec_game(decode_html)
elif com == "towers":
    from modules.htmldecoder.towers import decode_html
    exec_game(decode_html)
elif com == "tracks":
    raise ValueError("Pas encore disponible pour extract")
    from modules.jeux.tracks import Game
elif com == "undead":
    raise ValueError("Pas encore disponible pour extract")
    from modules.jeux.undead import Undead
elif com == "unequal":
    from modules.htmldecoder.unequal import decode_html
    exec_game(decode_html)
elif com == "yingyang":
    from modules.htmldecoder.yingyang import decode_html
    exec_game(decode_html)
else:
    print(f"Commande inconnue")
    sys.exit(1)

