from modules.solvers.lits import Tetromino

class TestTetromino:
    def test_normalize(self):
        assert Tetromino.normalize_coords([(5,3),(5,4),(6,2),(6,3)]) == ((0,0),(0,1),(1,1),(1,2))
        assert Tetromino.normalize_coords([(1, 1), (1, 2), (2, 2), (3, 2)]) == ((0,0),(1,0),(1,1),(1,2))
        
    
    def test_make_Tetromino(self):
        assert Tetromino.from_pos([(5,3),(5,4),(6,2),(6,3)]) == Tetromino.S