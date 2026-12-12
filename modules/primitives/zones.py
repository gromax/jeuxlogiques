from typing import Any
from modules.primitives.cellgroup import CellGroup
from modules.primitives.cell import Cell
from modules.primitives.types import PAIRE
import modules.tathamdecoder as tat

class Zones:
    """
    Représente un ensemble de zones d'une grille de jeu
    sert à décoder la description d'une grille de jeu à partir d'une chaîne de caractères
    et à fournir les zones de la grille
    """

    __labels:list[int]  # permet de donner un numéro de zone pour chaque cellule
    __width:int
    __height:int
    __horNumber:int # nombre de murs horizontaux
    __verNumber:int # nombre de murs verticaux
    __verWall:list[bool]
    __horWall:list[bool]
    __cells:CellGroup

    def __init__(self, width:int, height:int):
        self.__width = width
        self.__height = height
        self.__labels = list(range(width*height))
        self.__horNumber  = width*(height-1)
        self.__verNumber = height*(width-1)
        # initialement, tous les murs sont mis
        self.__horWall = [True]*self.__horNumber
        self.__verWall = [True]*self.__verNumber
        self.__cells = CellGroup.make_from_size("cells", (width,height))

    def __cellTag(self, iline:int, icol:int) -> int:
        """
        renvoie le numéro de zone de la cellule (iline, icol)
        """
        assert 0 <= iline < self.__height
        assert 0 <= icol < self.__width
        return self.__labels[iline*self.__width + icol]
    
    def upLabel(self, oldLabel:int, newLabel:int):
        """
        remplace oldLabel par newLabel dans les labels de toutes les cellules
        """
        if oldLabel is newLabel:
            return
        for i in range(len(self.__labels)):
            if (self.__labels[i] == oldLabel):
                self.__labels[i] = newLabel

    def removeVerWall(self, index:int):
        """
        retire la cloison verticale d'indice index
        et met à jour les labels des cellules concernées
        """
        if not 0 <= index < self.__verNumber:
            return
        assert self.__verWall[index]
        self.__verWall[index] = False
        iline = index // (self.__width - 1)
        icol = index % (self.__width - 1)
        newLabel = self.__cellTag(iline, icol)
        oldLabel = self.__cellTag(iline, icol+1)
        self.upLabel(oldLabel, newLabel)

    def removeHorWall(self, index:int):
        """
        retire la cloison horizontale d'indice index
        et met à jour les labels des cellules concernées
        """
        if not 0 <= index < self.__horNumber:
            return
        assert self.__horWall[index]
        self.__horWall[index] = False
        icol = index // (self.__height - 1)
        iline = index % (self.__height - 1)
        newLabel = self.__cellTag(iline, icol)
        oldLabel = self.__cellTag(iline+1, icol)
        self.upLabel(oldLabel, newLabel)

    @property
    def labels(self) -> list[int]:
        """
        renvoie une copie de la liste des labels des cellules
        """
        return self.__labels.copy()

    @classmethod
    def tag_to_id(cls, chaine:str) -> str:
        """
        produit un id type tatham avec une chaine décrivant graphiquement la grille comme
        AAA
        ABC
        BBC
        """
        lines = [line.strip() for line in chaine.split('\n')]
        lines = [line for line in lines if line != ""]
        return cls.array_to_id(lines)

    @classmethod
    def from_tag_array(cls, width:int, tags:list[Any]) -> "Zones":
        """
        width: largeur de grille
        tags: list d'items représent une case de grille parcourue en ordre lexicographique
        renvoie l'objet Zones correspondant
        """
        assert width > 0
        N = len(tags)
        height = N//width
        assert width*height == N
        z = Zones(width, height)
        for iline in range(height):
            for icol in range(width-1):
                if tags[iline*width+icol] == tags[iline*width+icol+1]:
                    z.removeRightWall(iline, icol)
        for icol in range(width):
            for iline in range(height-1):
                if tags[iline*width+icol] == tags[(iline+1)*width+icol]:
                    z.removeBottomWall(iline, icol)
        return z

    @classmethod
    def from_path(cls, width:int, height:int, path:list[list[tuple[int,int]]]) -> "Zones":
        """
        le chemin spécifie des tracés sous forme [(line_start, col_start), (dline,dcol), ...]
        """
        # on part de mur vides
        ver_walls = [False]*((width-1)*height)
        hor_walls = [False]*((height-1)*width)
        for trait in path:
            iline, icol = trait[0]
            for (diline, dicol) in trait[1:]:
                assert diline*dicol == 0, "Pas de trait en biais !"
                assert diline+dicol > 0, "seulement en positif"
                if dicol == 0:
                    # c'est un trait vertical à la ligne iline
                    for niline in range(iline, iline+diline):
                        # on ajoute le mur en nline et icol
                        ver_walls[niline*(width-1)+icol-1] = True
                    iline += diline
                else:
                    # c'est un horizontal
                    for nicol in range(icol, icol+dicol):
                        # on ajoute le mur en nline et icol
                        hor_walls[nicol*(height-1)+iline-1] = True
                    icol += dicol
        z = Zones(width, height)
        for i,w in enumerate(ver_walls):
            if not w:
                z.removeVerWall(i)
        for i,w in enumerate(hor_walls):
            if not w:
                z.removeHorWall(i)
        return z

    @classmethod
    def array_to_id(cls, lines:list[str]|list[list[Any]]) -> str:
        height = len(lines)
        s = [len(line) for line in lines]
        assert min(s) == max(s), "longueurs différentes !"
        width = min(s)
        verWalls = []
        for i in range(height):
            for j in range(width-1):
                verWalls.append(lines[i][j] != lines[i][j+1])
        horWalls = []
        for j in range(width):
            for i in range(height-1):
                horWalls.append(lines[i][j] != lines[i+1][j])
        walls = verWalls + horWalls
        wallsStr = ""
        c = 0
        for w in walls:
            if w and c>0:
                wallsStr += chr(ord('a')  + c - 1)
                c= 0
            elif w:
                wallsStr += '_'
            else:
                c += 1
        if c>0:
            wallsStr += chr(ord('a')  + c - 1)
        
        index = 0
        c = 1
        while index<len(wallsStr)-1:
            if wallsStr[index] != wallsStr[index+1] and c <= 2:
                index += 1
                c = 1
            elif wallsStr[index] == wallsStr[index+1] and c < 8:
                index += 1
                c += 1
            else:
                # cas d'un remplacement
                # index est donc la cième répétition du caractère
                wallsStr = wallsStr[:index-c+2] + str(c) + wallsStr[index+1:]
                index = index - c + 3
                c= 1
        if c>2:
            wallsStr = wallsStr[:-c+1] + str(c)
        return str(width)+"x"+str(height)+":"+wallsStr

    @classmethod
    def makeFromStr(cls, width:int, height:int, code:str) -> "Zones":
        """
        code: une chaîne de caractères décrivant la grille de jeu, au format:
            Par exemple, pour une grille de taille 6, on peut avoir:
            aa_4a_3a_a_3a__a_a_aa_a_3a_a__aa_a4
            où:
            - le chiffre indique une répétition. Par ex _4 veut dire _ _ _ _
            - _ veut dire que la prochaine limite verticale sera une cloison
            - a veut dire que l'on sautera la prochaine cloison, b on sautera 2 cloisons...
        renvoie l'objet Zones correspondant à la description de la grille
        """
        # aa_4a_3a_a_3a__a_a_aa_a_3a_a__aa_a4
        # le chiffre indique une répétition. Par ex _4 veut dire _ _ _ _
        # _ veut dire que la prochaine limite verticale sera une cloison
        # a veut dire que l'on sautera la prochaine cloison, b on sautera 2 cloisons...
        N_hor = width*(height-1) # nombre max de murs horizontaux
        N_ver = height*(width-1) # nombre max de murs verticaux
        N = N_hor + N_ver
        indices = tat.decode_list_int(
            code,
            size=N,
            count_empty_spaces=True
        )
        walls = [False]*N
        for index in indices:
            walls[index] = True
        
        verWalls = walls[:N_ver]
        horWalls = walls[N_ver:]

        g = Zones(width, height)
        for i, item in enumerate(verWalls):
            if not item:
                g.removeVerWall(i)
        for i, item in enumerate(horWalls):
            if not item:
                g.removeHorWall(i)
        return g

    def toTathamStr(self) -> str:
        walls = self.__verWall + self.__horWall
        assert len(walls) > 0
        indices = [i for i,v in enumerate(walls) if v]
        code = tat.code_list_int(
            indices,
            size=len(walls),
            count_empty_spaces=True,
            group=True
        )
        if self.width == self.height:
            return f"{self.width}:{code}"
        return f"{self.width}x{self.height}:{code}"

    def __coords_with_label(self, label:int) -> list[PAIRE]:
        """
        label: numéro de zone demandée
        renvoie la liste des coordonnées des cellules de la zone de numéro label
        """
        return [(i//self.__width, i%self.__width) for i, lab in enumerate(self.__labels) if lab == label]

    @property
    def cells(self) -> CellGroup:
        return self.__cells
    
    @property
    def width(self) -> int:
        return self.__width

    @property
    def height(self) -> int:
        return self.__height


    def zones(self)->tuple[list[CellGroup], list[CellGroup], list[CellGroup]]:
        """
        renvoie les listes de zones pour les lignes, les colonnes, et les zones de la grille
        """
        lines = [CellGroup(f"line {i}") for i in range(self.__height)]
        cols = [CellGroup(f"col {i}") for i in range(self.__width)]
        zones = []
        for lab in set(self.__labels):
            z = CellGroup(lab)
            coordsList = self.__coords_with_label(lab)
            for iline, icol in coordsList:
                cell:Cell = self.__cells.getCell(iline, icol)
                lines[iline].add_coord(iline, icol,cell)
                cols[icol].add_coord(iline, icol, cell)
                z.add_coord(iline, icol, cell)
            zones.append(z)
        return lines, cols, zones

    def removeRightWall(self, iline:int, icol:int):
        """
        supprime le mur à droite de la cell en iline, icol
        """
        assert 0 <= iline < self.__height
        assert 0 <= icol < self.__width
        if icol == self.__width - 1:
            return
        self.removeVerWall(iline * (self.__width-1) + icol)

    def removeBottomWall(self, iline:int, icol:int):
            """
            supprime le mur en bas de la cell en iline, icol
            """
            assert 0 <= iline < self.__height
            assert 0 <= icol < self.__width
            if iline == self.__height - 1:
                return
            self.removeHorWall(icol * (self.__height-1) + iline)
    
    def zones_ij(self) -> list[list[PAIRE]]:
        """
        Chaque groupe est une liste de (i,j). Renvoie la liste de ces groupes
        """
        return [self.__coords_with_label(lab) for lab in set(self.__labels)]
    
    def toLettersTags(self) -> str:
        """
        renvoie un grille de forme
        AAA
        ABC
        BBC
        """
        lines = []
        for iline in range(self.__height):
            tag_line = [self.__cellTag(iline, icol) for icol in range(self.__width)]
            letter_line = [chr(ord('A')+i) for i in tag_line]
            str_line = "".join(letter_line)
            lines.append(str_line)
        return "\n".join(lines)
