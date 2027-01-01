"""
Fonction permettant de sélectionner le bon jeu
selon le nom demandé
"""
from modules.jeux.game import AbstractGame

GAMES = [
    'adjacent',
    'aquarium',
    'battleships',
    'bridges',
    'camping',
    'domino',
    'filling',
    'galaxy',
    'heyawake',
    'hitori',
    'kenken',
    'lits',
    'loopy',
    'norinori',
    'nurikabe',
    'palisade',
    'pearl',
    'range',
    'slant',
    'square',
    'stitches',
    'techtonic',
    'thermometres',
    'towers',
    'tracks',
    'undead',
    'unequal',
    'yingyang'
]

def select(name:str) -> type[AbstractGame]:
    if name == "adjacent":
        from modules.jeux.adjacent import Adjacent
        return Adjacent
    if name == "aquarium":
        from modules.jeux.aquarium import Aquarium
        return Aquarium
    if name == "battleships":
        from modules.jeux.battleships import Battleships
        return Battleships
    elif name == "bridges" or name == "ponts":
        from modules.jeux.bridges import Bridges
        return Bridges
    elif name == "camping":
        from modules.jeux.camping import Camping
        return Camping
    elif name == "domino":
        from modules.jeux.domino import Domino
        return Domino
    elif name == "filling":
        from modules.jeux.filling import Filling
        return Filling
    elif name == "galaxy":
        from modules.jeux.galaxy import Galaxy
        return Galaxy
    elif name == "heyawake":
        from modules.jeux.heyawake import Heyawake
        return Heyawake
    elif name == "hitori":
        from modules.jeux.hitori import Hitori
        return Hitori
    elif name == "kenken":
        from modules.jeux.kenken import Kenken
        return Kenken
    elif name == "lits":
        from modules.jeux.lits import Lits
        return Lits
    elif name == "loopy":
        from modules.jeux.loopy import Loopy
        return Loopy
    elif name == "norinori":
        from modules.jeux.norinori import Norinori
        return Norinori
    elif name == "nurikabe":
        from modules.jeux.nurikabe import Nurikabe
        return Nurikabe
    elif name == "palisade":
        from modules.jeux.palisade import Palisade
        return Palisade
    elif name == "pearl":
        from modules.jeux.pearl import Pearl
        return Pearl
    elif name == "range":
        from modules.jeux.range import Range
        return Range
    elif name == "slant":
        from modules.jeux.slant import Slant
        return Slant
    elif name == "square":
        from modules.jeux.square import Square
        return Square
    elif name == "star":
        from modules.jeux.star import Star
        return Star
    elif name == "stitches":
        from modules.jeux.stitches import Stitches
        return Stitches
    elif name == "techtonic":
        from modules.jeux.techtonic import Techtonic
        return Techtonic
    elif name == "thermometres":
        from modules.jeux.thermometres import Thermometres
        return Thermometres
    elif name == "towers":
        from modules.jeux.towers import Towers
        return Towers
    elif name == "tracks":
        from modules.jeux.tracks import Tracks
        return Tracks
    elif name == "undead":
        from modules.jeux.undead import Undead
        return Undead
    elif name == "unequal":
        from modules.jeux.unequal import Unequal
        return Unequal
    elif name == "yingyang":
        from modules.jeux.yingyang import YingYang
        return YingYang
    raise ValueError(f"Le jeu {name} n'existe pas.")


