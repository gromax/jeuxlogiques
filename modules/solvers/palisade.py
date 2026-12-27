from modules.container.palisade import Palisade as Data
from ortools.sat.python import cp_model

DELTAS = ((1,0),(-1,0),(0,1),(0,-1))
class Solver:
    data:Data

    def __init__(self, data:Data):
        self.data = data

    def __neighbors(self, i:int, j:int, with_ext:bool)->list[tuple[int,int]]:
        """
        voisins
        """
        pos = [(i+di, j+dj) for (di,dj) in DELTAS]
        if with_ext:
            return [(ni,nj) if 0 <= ni < self.data.height and 0 <= nj < self.data.width else (-1,-1) for (ni,nj) in pos]
        return [(ni,nj) for (ni,nj) in pos if 0 <= ni < self.data.height and 0 <= nj < self.data.width]

    def solve(self) -> list[int]|bool:
        N = self.data.height * self.data.width
        NZ = N // self.data.zoneSize # nombres de zones
        model = cp_model.CpModel()

        # -------------------------
        # Variables cellules
        # -------------------------
        cells = {}
        # cellule extérieure, sera la zone 0
        cells[(-1,-1)] = model.new_int_var(0,NZ,f"c_ext")
        model.add(cells[-1,-1] == 0)

        for iline in range(self.data.height):
            for icol in range(self.data.width):
                cells[iline,icol] = model.new_int_var(1,NZ,f"c_{iline}_{icol}")

        # -------------------------
        # contraintes
        # -------------------------
        for (iline,icol), clue in self.data.clues.items():
            walls = []
            for niline, nicol in self.__neighbors(iline,icol,True):
                wall = model.new_bool_var(f"wall_({iline},{icol})-({niline},{nicol})")
                model.add(cells[iline,icol] == cells[niline,nicol]).only_enforce_if(wall.Not())
                model.add(cells[iline,icol] != cells[niline,nicol]).only_enforce_if(wall)
                walls.append(wall)
            model.add(sum(walls) == clue)

        #-------------------------
        # nombre de cellules par zone
        #-------------------------
        zones = {}
        for iZone in range(1,NZ+1):
            im_in_Zone = []
            for iline in range(self.data.height):
                for icol in range(self.data.width):
                    im_in = model.new_bool_var(f"({iline},{icol}) in #{iZone}")
                    im_in_Zone.append(im_in)
                    zones[iline,icol,iZone] = im_in
                    model.add(cells[iline,icol]==iZone).only_enforce_if(im_in)
                    model.add(cells[iline,icol]!=iZone).only_enforce_if(im_in.Not())
            model.add(sum(im_in_Zone) == self.data.zoneSize)

        # -------------------------
        # flux des zones
        # -------------------------
        # on ne connaît pas la case racine il faut donc une racine par zone
        roots = {}
        for iZone in range(1,NZ+1):
            roots_of_Zone = []
            for iline in range(self.data.height):
                for icol in range(self.data.width):
                    r = model.new_bool_var(f"({iline},{icol}) is #{iZone} root")
                    roots[iline,icol,iZone] = r
                    model.add(r <= zones[iline,icol,iZone])
                    roots_of_Zone.append(r)
            # Une seule racine pour chaque zone
            model.add(sum(roots_of_Zone) == 1)

        # il y a un flux par zone
        flux = {}
        for iZone in range(1,NZ+1):
            for iline in range(self.data.height):
                for icol in range(self.data.width):
                    for niline,nicol in self.__neighbors(iline,icol,False):
                        flux[iline,icol,niline,nicol,iZone] = model.new_int_var(0, self.data.zoneSize, f"flux({iline},{icol})->({niline},{nicol}) pour #{iZone}")
                        # flux seulement entre cellules actives
                        model.add(flux[iline,icol,niline,nicol,iZone] <= self.data.zoneSize * zones[iline,icol,iZone])
                        model.add(flux[iline,icol,niline,nicol,iZone] <= self.data.zoneSize * zones[niline,nicol,iZone])
        # -------------------------
        # conservation du flux
        # -------------------------
        for iZone in range(1,NZ+1):
            for iline in range(self.data.height):
                for icol in range(self.data.width):
                    incoming = []
                    outgoing = []

                    for niline,nicol in self.__neighbors(iline,icol,False):
                        incoming.append(flux[niline,nicol,iline,icol,iZone])
                        outgoing.append(flux[iline,icol,niline,nicol,iZone])

                    delta = sum(incoming) - sum(outgoing)
                    model.add(delta == 1 - self.data.zoneSize).only_enforce_if(roots[iline,icol,iZone])
                    model.add(delta == zones[iline,icol,iZone]).only_enforce_if(roots[iline,icol,iZone].Not())
        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 20

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.data.full_game_id} insoluble !")
        if status == cp_model.MODEL_INVALID:
            print(f"{self.data.full_game_id} > modèle invalide !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            return [int(solver.Value(cells[i//self.data.width,i%self.data.width])) for i in range(N)]
        return False