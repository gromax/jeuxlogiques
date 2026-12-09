from collections.abc import Mapping
PAIRE = tuple[int,int]
TuPAIRES = tuple[PAIRE,...]
LiPAIRES = list[PAIRE]
MCLUES = Mapping[PAIRE,int]
DCLUES = dict[PAIRE,int]
MCLUES_B = Mapping[PAIRE,bool]
DCLUES_B = dict[PAIRE,bool]
