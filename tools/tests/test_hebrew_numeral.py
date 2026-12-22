import siddur_build.hebrew_numeral


def test_units_tens_and_hundreds():
    assert siddur_build.hebrew_numeral.of(1) == "א"
    assert siddur_build.hebrew_numeral.of(20) == "כ"
    assert siddur_build.hebrew_numeral.of(119) == "קיט"
    assert siddur_build.hebrew_numeral.of(150) == "קנ"


def test_fifteen_and_sixteen_avoid_the_divine_name():
    assert siddur_build.hebrew_numeral.of(15) == "טו"
    assert siddur_build.hebrew_numeral.of(16) == "טז"
    assert siddur_build.hebrew_numeral.of(115) == "קטו"


def test_hundreds_above_four_hundred_are_composed():
    assert siddur_build.hebrew_numeral.of(500) == "תק"
    assert siddur_build.hebrew_numeral.of(700) == "תש"
    assert siddur_build.hebrew_numeral.of(787) == "תשפז"
    assert siddur_build.hebrew_numeral.of(800) == "תת"
    assert siddur_build.hebrew_numeral.of(900) == "תתק"


def test_marks_go_before_the_last_letter_or_after_a_single_letter():
    assert siddur_build.hebrew_numeral.with_marks("תשפז") == 'תשפ"ז'
    assert siddur_build.hebrew_numeral.with_marks("ה") == "ה׳"
    assert siddur_build.hebrew_numeral.with_marks("טו") == 'ט"ו'
