import sys
import modules.jeux.selecteur as selector

if len(sys.argv) <= 2:
    print("Vous disposez des commandes :")
    for name in selector.GAMES:
        print(f'{name} "<-- code ou http:difficulty ou file:filename -->"')
    sys.exit(1)

name = sys.argv[1]
command = sys.argv[2]
Game = selector.select(name)

if command.startswith("http"):
    url = command.split(":",1)[1].strip() if ":" in command else ""
    grid = Game(url=url)
elif command.startswith("file:"):
    file = command.split(':')[1]
    grid = Game(file=file)
else:
    grid = Game(tatham=command)
print(grid.tex())
