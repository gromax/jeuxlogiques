import modules.tathamdecoder.misc as misc

class TestTathamMisc:
    def test_list_to_code(self):
        assert misc.code_list_int([2,6,12,13], count_empty_spaces=True) == "bce_"
        assert misc.code_list_int([2,6,12,13], count_empty_spaces=False) == "cdfa"
        assert misc.code_list_int([0,5,7], count_empty_spaces=True) == "_da"
        assert misc.code_list_int([0,5,7], count_empty_spaces=False) == "aeb"
        assert misc.code_list_int([0,5,7], count_empty_spaces=False, size=10) == "aebc"

    def test_code_to_list(self):
        assert misc.decode_list_int("bce_", count_empty_spaces=True) == [2,6,12,13]
        assert misc.decode_list_int("cdfa", count_empty_spaces=False) == [2,6,12,13]
        assert misc.decode_list_int("_da", count_empty_spaces=True) == [0,5,7]
        assert misc.decode_list_int("aeb", count_empty_spaces=False) == [0,5,7]
        assert misc.decode_list_int("aebc", count_empty_spaces=False, size=10) == [0,5,7]
        assert misc.decode_list_int("aebc", count_empty_spaces=False) == [0,5,7,10]
        assert misc.decode_list_int("azc", count_empty_spaces=True, z_extends=True) == [1,30]
        assert misc.decode_list_int("azc", count_empty_spaces=False, z_extends=True) == [0,28]
        assert misc.decode_list_int("azc", count_empty_spaces=True, z_extends=False) == [1,28,32]