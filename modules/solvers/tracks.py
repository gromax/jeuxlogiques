from __future__ import annotations
from ortools.sat.python import cp_model
from modules.primitives.direction import Direction
from modules.container.tracks import Tracks as Data

ADDRESS = tuple[int,int]
Symbol = tuple[Direction,Direction]

class Solver:
    data:Data

    def __init__(self, data:Data):
        self.data = data

    def solve(self) -> list[tuple[int,int]]|bool:
        # on commence par créer la grille de cellules
        model = cp_model.CpModel()
        H = self.data.height
        W = self.data.width
        N = H*W
        cells:dict[ADDRESS,cp_model.BoolVarT] = {
            (index//W, index%W):model.new_bool_var(f"cell[{index//W},{index%W}]")
            for index in range(N)
        }
        # on ajoute un index pour AB
        cellA = model.new_bool_var(f"cellA")
        cells[self.data.A] = cellA
        model.add(cellA == True)
        cellB = model.new_bool_var(f"cellB")
        cells[self.data.B] = cellB
        model.add(cellB == True)

        # contraintes de bord
        for iline in range(H):
            clue = self.data.right[iline]
            if clue<0:
                continue
            line = [cells[iline,icol] for icol in range(W)]
            model.add(sum(line)==clue)
        for icol in range(W):
            clue = self.data.top[icol]
            if clue<0:
                continue
            column = [cells[iline,icol] for iline in range(H)]
            model.add(sum(column)==clue)


        passages:dict[tuple[int,int,Direction],cp_model.BoolVarT] = {}
        for iline,icol in cells:
            for dir in [Direction.RIGHT, Direction.DOWN]:
                di, dj = dir.delta()
                if (iline+di, icol+dj) not in cells:
                    continue
                w = model.new_bool_var(f"wall[{iline},{icol},{dir}")
                passages[iline,icol,dir] = w
                passages[iline+di, icol+dj, dir.opposite()] = w

        # aucun passage pour cellule inactive
        # un passage pour cellules A et B
        # 2 passages pour cellule active
        for iline, icol in cells:
            cell_walls = [
                passages[iline,icol, dir]
                for dir in Direction
                if (iline,icol,dir) in passages
            ]
            if iline == H or icol < 0:
                # A ou B
                model.add(sum(cell_walls) == 1)
                continue
            model.add(sum(cell_walls) == 2).only_enforce_if(cells[iline,icol])
            model.add(sum(cell_walls) == 0).only_enforce_if(cells[iline,icol].Not())

        # lecture des rails donnés
        for (iline,icol), s in self.data.rails.items():
            model.add(cells[iline,icol] == True)
            for dir in s:
                model.add(passages[iline,icol,dir]==True)



        # connexité de l'ensemble
        # on ne peut pas forcément compter sur les clues qui pourraien ne pas être données entièrement
        if sum([1 for v in self.data.top if v>=0]) == self.data.width:
            n_activ = sum(self.data.top) + 2
        elif sum([1 for v in self.data.right if v>=0]) == self.data.height:
            n_activ = sum(self.data.right) + 2
        else:
            n_activ = model.new_int_var(2, N+2, f"n_activ")
        model.add(n_activ == sum(c for c in cells.values()))

        flux = {}
        deltas = []
        for d in Direction:
            di, dj = d.delta()
            deltas.append((di, dj, d.opposite()))
        for iline,icol in cells:
            for dir in Direction:
                di, dj = dir.delta()
                if (iline+di,icol+dj) not in cells:
                    continue
                flux[iline,icol,dir] = model.new_int_var(0, N+2, f"flux[{iline},{icol},{dir}]")
                # le flux n'est possible que si le passage est actif
                model.add(flux[iline,icol,dir]<= (N+2)*passages[iline,icol,dir])
        # conservation du flux
        for iline,icol in cells:
            outgoing = sum([
                flux[iline,icol,dir]
                for dir in Direction
                if (iline,icol,dir) in flux
            ])
            incoming = sum([
                flux[iline+di, icol+dj, diropp]
                for di, dj, diropp in deltas
                if (iline+di, icol+dj, diropp) in flux
            ])
            if iline == H:
                # point de départ en bas, root
                model.add(incoming-outgoing == 1 - n_activ)
            else:
                # tout autre cellule
                model.add(incoming - outgoing == cells[iline,icol])

        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.data.full_game_id} insoluble !")
        if status == cp_model.FEASIBLE or status == cp_model.OPTIMAL:
            # il suffit de parcourir les addresses 
            p = {key:solver.Value(passages[key]) for key in passages }
            return self.__get_path(p)
        return False

    def __get_path(self, passages:dict[tuple[int,int,Direction],bool]) -> list[tuple[int,int]]:
        """
        reçoit la liste des passages actifs et renvoie un chemin
        """
        iline, icol = self.data.A
        path:list[tuple[int,int]] = [(iline,icol)]
        iline_end, icol_end = self.data.B
        counter = self.data.height * self.data.width + 2 # pour prévenir d'une boucle infinie
        while (iline,icol) != (iline_end, icol_end) and counter>0:
            counter -= 1
            # accéder aux passages actifs de iline,icol
            dirs = [
                dir for dir in Direction if passages.get((iline,icol,dir), False)
            ]
            assert len(dirs) == 1
            next_dir = dirs[0]
            passages[iline,icol,next_dir] = False
            di, dj = next_dir.delta()
            iline += di
            icol += dj
            path.append((iline,icol))
            passages[iline,icol,next_dir.opposite()] = False
        last = path[-1]
        assert last == (iline_end, icol_end)
        return path