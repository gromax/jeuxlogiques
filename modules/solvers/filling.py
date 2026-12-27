from ortools.sat.python import cp_model
from modules.container.filling import Filling as Data

class Solver:
    __data:Data

    def __init__(self, data:Data):
        self.__data = data

    def __neighbors(self, i:int, j:int) -> list[tuple[int,int]]:
        DELTAS = [(1,0),(-1,0),(0,1),(0,-1)]
        return [
            (i+di, j+dj)
            for di,dj in DELTAS
            if 0 <= i+di < self.__data.height and 0 <= j+dj < self.__data.width
        ]

    def __neighbors_indexes(self, index:int) -> list[int]:
        iline = index//self.__data.width
        icol = index%self.__data.width
        return [
            ni*self.__data.width + nj for ni,nj in self.__neighbors(iline,icol)
        ]

    def __dist(self, i:int, j:int) -> int:
        """
        renvoie la distance norme 1 entre les indices i et j
        """
        W = self.__data.width
        return abs(i//W -j//W) + abs(i%W - j%W)

    def solve(self) -> list[int]|bool:
        W = self.__data.width
        H = self.__data.height
        N = H * W
        DINF = 9 # dès que la distance atteint 9, c'est considéré comme infini
        model = cp_model.CpModel()
        cells:dict[int,cp_model.IntVar] = {
            index:model.new_int_var(1,9,f"cells[{index}]")
            for index in range(N)
        }

        for (iline,icol), clue in self.__data.clues.items():
            model.add(cells[iline*W+icol] == clue)

        # autrement, la seule contrainte est de former des zones connexes de bonne taille
        # Pour chaque case d'indice index, je vais considérer une distance
        # dist[i,j] == DINF pour des cellules non connexes ou pas le même numéro
        # dist[j,i] = dist[i,j]
        # dist[i,i] == 0
        # dist[i,j] == dist[i,jn] + 1, jn voisin de j
        #    si dist[i,j] < DINF et que jn et i ont même numéro, ce pour au moins un voisin jn
        dist:dict[tuple[int,int],cp_model.IntVar] = {}
        same_group:dict[tuple[int,int],cp_model.BoolVarT]= {}
        group:list[cp_model.IntVar] = [ # identifiant du groupe de la cellule
            model.new_int_var(0,N-1,f"group[{i}]")
            for i in range(N)
        ]
        same_digit:dict[tuple[int,int],cp_model.BoolVarT]= {}
        for i in range(N):
            dist[i,i] = model.new_int_var(0,DINF,f"dist[{i},{i}]")
            model.add(dist[i,i]==0)
            same_group[i,i] = model.new_bool_var(f"group[{i}]==group[{i}]")
            model.add(same_group[i,i]==True)
            for j in range(i+1,N):
                d = model.new_int_var(0,DINF,f"dist[{i},{j}]")
                s = model.new_bool_var(f"group[{i}]==group[{j}]")
                dist[i,j] = d
                dist[j,i] = d
                same_group[i,j] = s
                same_group[j,i] = s
                model.add(group[i]==group[j]).only_enforce_if(s)
                model.add(group[i]!=group[j]).only_enforce_if(s.Not())
                if self.__dist(i,j)>=DINF:
                    # trop loins pour être ensembles
                    model.add(s==False)
                    model.add(d==DINF)
                model.add(d==DINF).only_enforce_if(s.Not())
                model.add(d<cells[i]).only_enforce_if(s)
                model.add(d<cells[j]).only_enforce_if(s)
                same_digit[i,j] = model.new_bool_var(f"cells[{i}] == cells[{j}]")
                same_digit[j,i] = same_digit[i,j]
                c1 = cells[i]
                c2 = cells[j]
                model.add(c1==c2).only_enforce_if(same_digit[i,j])
                model.add(c1!=c2).only_enforce_if(same_digit[i,j].Not())
                model.add(s == False).only_enforce_if(same_digit[i,j].Not())
                # mais si deux cellules voisines ont le même nombre, elles sont dans le même groupe
                if self.__dist(i,j) == 1:
                    model.add(s == True).only_enforce_if(same_digit[i,j])
                    model.add(d == 1).only_enforce_if(s)



        # on refait un tour quand ils sont tous créés
        for i in range(N):
            for j in range(N):
                if i == j:
                    continue
                d = dist[i,j]
                s = same_group[i,j]
                # on parcours les voisins de j
                parents_candidates = []
                for jn in self.__neighbors_indexes(j):
                    p = model.new_bool_var(f"{jn} parent de {j} dans {i}->{j}")
                    # j,jn doivent être dans le groupe de i
                    model.add(p<=same_group[i,jn])
                    model.add(p<=same_group[j,jn])
                    model.add(dist[i,j] == dist[i,jn]+1).only_enforce_if(p)
                    parents_candidates.append(p)
                model.add(sum(parents_candidates)>=1).only_enforce_if(same_group[i,j])
        # et maintenant il faut compter les éléments d'un groupe
        """
        for (iline, icol),v in self.__data.clues.items():
            i = iline*W+icol
            group_clue = [same_group[i,j] for j in range(N)]
            model.add(sum(group_clue) == v)
        """
        for i in range(N):
            group_clue = [same_group[i,j] for j in range(N)]
            model.add(sum(group_clue) == cells[i])


        # -------------------------
        # solve
        # -------------------------

        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 15

        status = solver.Solve(model)
        if status == cp_model.INFEASIBLE:
            print(f"{self.__data.full_game_id} insoluble !")
        if not(status == cp_model.FEASIBLE or status == cp_model.OPTIMAL):
            return False

        # il faut construire les groupes
        # on va étiqueter chaque cellule par l'index de la première cellule avec qui elle est jointe
        out:list[int] = list(range(N))
        for i in range(1,N):
            for j in range(i):
                if solver.Value(same_group[j,i]):
                    out[i] = j
                    break
        return out
