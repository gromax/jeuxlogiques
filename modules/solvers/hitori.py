from ortools.sat.python import cp_model
from modules.container.hitori import Hitori as Data
from modules.primitives.types import PAIRE

class Solver:
    __width:int
    __height:int
    __clues:tuple[int,...]

    def __init__(self, data:Data):
        self.__width = data.width
        self.__height = data.height
        self.__clues = data.clues

    def __neighbors(self, i:int, j:int) -> list[PAIRE]:
        """
        voisins
        """
        DELTAS = [(1,0),(-1,0),(0,1),(0,-1)]
        return [
            (i+di, j+dj) for di,dj in DELTAS
            if 0 <= i+di < self.__height and 0 <= j+dj < self.__width
        ]

    def __DR_neighbors(self, i:int, j:int) -> list[PAIRE]:
        """
        voisins bas et droite
        """
        DELTAS = [(1,0),(0,1)]
        return [
            (i+di, j+dj) for di,dj in DELTAS
            if 0 <= i+di < self.__height and 0 <= j+dj < self.__width
        ]

    def __doublons(self)->list[list[tuple[int,int]]]:
        """
        recherche des index en conflits, c'est à dire sur une même ligne ou une même colonne
        et contenant le même numéro
        """
        out = []
        for iline in range(self.__height):
            # commençons par lire la ligne
            line = self.__clues[iline*self.__width:(iline+1)*self.__width]
            values = set(line)
            for v in values:
                if line.count(v)<=1:
                    continue
                icols = [i for i,value in enumerate(line) if v == value]
                out.append([(iline,icol) for icol in icols])
        for icol in range(self.__width):
            # ensuites colonnes
            column = self.__clues[icol::self.__width]
            values = set(column)
            for v in values:
                if column.count(v)<=1:
                    continue
                ilines = [i for i,value in enumerate(column) if v == value]
                out.append([(iline,icol) for iline in ilines])
        return out

    def solve(self) -> list[bool]|bool:
        W = self.__width
        H = self.__height
        assert W>1 and H>0 # pour pourvoir assumer qu'il y a une case (0,0) et (0,1)
        N = W*H
        clues = self.__clues
        model = cp_model.CpModel()

        blacks:dict[PAIRE,cp_model.BoolVarT] = {
            (index//W,index%W):model.new_bool_var(f"blacks[{index}]")
            for index in range(N)
        }

        # 2 cases noires non voisines
        for index in range(N):
            iline = index//W
            icol = index%W
            for (niline, nicol) in self.__DR_neighbors(iline, icol):
                # dans 2 voisines, au moins une blanche
                model.add_bool_or([blacks[iline,icol].Not(), blacks[niline, nicol].Not()])

        # cherchons les doublons
        dbls = self.__doublons()
        for group in dbls:
            bvars = [blacks[address] for address in group]
            model.add(sum(bvars)==len(bvars)-1) # toutes noires sauf une
        doubled:set[tuple[int,int]] = set()
        for group in dbls:
            for item in group:
                doubled.add(item)
        for index in range(N):
            iline = index//W
            icol = index % W
            if (iline,icol) not in doubled:
                # une case non doublée peut passer en blanc
                model.add(blacks[iline,icol] == False)
        
        # reste à traduire la connexité des cases blanches
        nwhites = model.new_int_var(0,N,"Nombres de cases blanches")
        model.add(nwhites == N - sum(blacks.values()))

        flux = {}
        for index in range(N):
            iline = index//W
            icol = index % W
            for niline,nicol in self.__neighbors(iline,icol):
                flux[iline,icol,niline,nicol] = model.new_int_var(0, N, f"river({iline},{icol})->({niline},{nicol})")
                # flux seulement entre deux cellules blanches
                model.add(flux[iline,icol,niline,nicol] <= N * blacks[iline,icol].Not())
                model.add(flux[iline,icol,niline,nicol] <= N * blacks[niline,nicol].Not())
        # conservation du flux
        for index in range(N):
            iline = index//W
            icol = index % W
            incoming = sum(flux[niline,nicol,iline,icol] for niline,nicol in self.__neighbors(iline,icol))
            outgoing = sum(flux[iline,icol,niline,nicol] for niline,nicol in self.__neighbors(iline,icol))
            # on traite les cases (0,0) et (0,1) à part, l'une des 2 est blanche
            if (iline,icol) == (0,0):
                # si la case est noire, pas de flux
                model.add(incoming - outgoing == 0).only_enforce_if(blacks[0,0])
                # si case blanche, c'est le root
                model.add(incoming - outgoing == 1 - nwhites).only_enforce_if(blacks[0,0].Not())
            elif (iline,icol) == (0,1):
                # si la précédente est blanche, case normale
                model.add(incoming - outgoing == blacks[iline,icol].Not()).only_enforce_if(blacks[0,0].Not())
                # si case précédente est noire, celle est blanche et est root
                model.add(incoming - outgoing == 1 - nwhites).only_enforce_if(blacks[0,0])
            else:
                # case normale, pas root
                model.add(incoming - outgoing == blacks[iline,icol].Not())

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print("Insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [
                bool(solver.Value(blacks[index//W,index%W]))
                for index in range(N)
            ]
        return False

