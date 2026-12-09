import sys
import modules.jeux.selecteur as selector
from tqdm import tqdm


REPEAT = 10

if len(sys.argv) <= 2:
    print("Vous disposez des commandes :")
    for name in selector.GAMES:
        print(f'name difficulty [number]"')
    sys.exit(1)

name = sys.argv[1]
difficulty = sys.argv[2]
Game = selector.select(name)
number = int(sys.argv[3]) if len(sys.argv) == 4 else REPEAT

with open(f"./grids/{name}.{difficulty}.txt", "a", encoding="utf8") as f:
    for _ in tqdm(range(number)):
        data = Game.get_data_from_html(difficulty)
        f.write(data.game_id + "\n")