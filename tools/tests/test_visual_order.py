import siddur_build.visual_order


def test_letter_keeps_its_marks_together():
    assert siddur_build.visual_order.clusters("ZmiMFjN") == ["Zmi", "M", "Fj", "N"]


def test_word_is_reversed_by_letter_not_by_code():
    assert siddur_build.visual_order.to_visual("ZmiMFjN") == "NFjMZmi"


def test_word_order_is_reversed():
    assert siddur_build.visual_order.to_visual("AB CD") == "DC BA"


def test_parentheses_are_mirrored():
    assert siddur_build.visual_order.to_visual("(AB)") == "(BA)"


def test_numbers_stay_left_to_right():
    assert siddur_build.visual_order.to_visual("A 12") == "12 A"
