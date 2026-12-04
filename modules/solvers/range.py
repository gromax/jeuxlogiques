from ortools.sat.python import cp_model
from modules.container.range import Data
from modules.primitives.types import PAIRE

class Solver:
    __width:int
    __height:int
    __clues:dict[tuple[int,int],int]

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
        # nombre de cases visibles dans cette direction
        downs:dict[PAIRE,cp_model.IntVar] = {
            (index//W,index%W):model.new_int_var(-1,H,f"downs[{index}]")
            for index in range(N)
        }
        ups:dict[PAIRE,cp_model.IntVar] = {
            (index//W,index%W):model.new_int_var(-1,H,f"ups[{index}]")
            for index in range(N)
        }
        lefts:dict[PAIRE,cp_model.IntVar] = {
            (index//W,index%W):model.new_int_var(-1,W,f"lefts[{index}]")
            for index in range(N)
        }
        rights:dict[PAIRE,cp_model.IntVar] = {
            (index//W,index%W):model.new_int_var(-1,W,f"rights[{index}]")
            for index in range(N)
        }
        for index in range(N):
            iline = index//W
            icol = index%W
            if (iline,icol) in clues:
                model.add(blacks[iline,icol]==0)
            for (niline, nicol) in self.__DR_neighbors(iline, icol):
                # dans 2 voisines, au moins une blanche
                model.add_bool_or([blacks[iline,icol].Not(), blacks[niline, nicol].Not()])
            model.add(downs[iline,icol]==-1).only_enforce_if(blacks[iline,icol])
            model.add(ups[iline,icol]==-1).only_enforce_if(blacks[iline,icol])
            model.add(lefts[iline,icol]==-1).only_enforce_if(blacks[iline,icol])
            model.add(rights[iline,icol]==-1).only_enforce_if(blacks[iline,icol])
            model.add(downs[iline,icol]>=0).only_enforce_if(blacks[iline,icol].Not())
            model.add(ups[iline,icol]>=0).only_enforce_if(blacks[iline,icol].Not())
            model.add(lefts[iline,icol]>=0).only_enforce_if(blacks[iline,icol].Not())
            model.add(rights[iline,icol]>=0).only_enforce_if(blacks[iline,icol].Not())

            if iline>0:
                model.add(ups[iline,icol] == ups[iline-1,icol] + 1).only_enforce_if(blacks[iline,icol].Not())
            if iline<H-1:
                model.add(downs[iline,icol] == downs[iline+1,icol] + 1).only_enforce_if(blacks[iline,icol].Not())
            if icol>0:
                model.add(lefts[iline,icol] == lefts[iline,icol-1] + 1).only_enforce_if(blacks[iline,icol].Not())
            if icol<W-1:
                model.add(rights[iline,icol] == rights[iline,icol+1] + 1).only_enforce_if(blacks[iline,icol].Not())
            if (iline, icol) in clues:
                model.add(1+lefts[iline,icol]+rights[iline,icol]+ups[iline,icol]+downs[iline,icol]==clues[iline,icol])
        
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
            print([
                int(solver.Value(downs[index//W,index%W]))
                for index in range(N)
            ])
            print([
                int(solver.Value(ups[index//W,index%W]))
                for index in range(N)
            ])
            print([
                int(solver.Value(lefts[index//W,index%W]))
                for index in range(N)
            ])
            print([
                int(solver.Value(rights[index//W,index%W]))
                for index in range(N)
            ])
            
            return [
                bool(solver.Value(blacks[index//W,index%W]))
                for index in range(N)
            ]
        return False

