import siddur_build.hebrew_codec
import siddur_build.hebrew_labels
import siddur_build.visual_order


def test_month_names_follow_the_numbering_of_the_calendar_library():
    names = siddur_build.hebrew_labels.MONTH_NAMES
    assert names[1] == "ניסן" and names[7] == "תשרי" and names[10] == "טבת" and names[13] == "אדר ב׳"


def test_adar_in_a_leap_year_is_the_first_adar():
    assert siddur_build.hebrew_labels.LEAP_ADAR_FIRST == "אדר א׳"


def test_a_day_label_is_a_numeral_with_marks():
    assert siddur_build.hebrew_labels.day_label(11) == 'י"א'
    assert siddur_build.hebrew_labels.day_label(30) == "ל׳"


def test_a_year_label_drops_the_thousands():
    assert siddur_build.hebrew_labels.year_label(5787) == 'תשפ"ז'


def test_visual_labels_are_encoded_and_reversed_for_drawing():
    visual = siddur_build.hebrew_labels.visual_labels()
    assert visual["days"][11] == siddur_build.visual_order.to_visual(siddur_build.hebrew_codec.encode('י"א'))
    assert visual["months"][10] == siddur_build.visual_order.to_visual(siddur_build.hebrew_codec.encode("בטבת"))
    assert visual["years"][5787] == siddur_build.visual_order.to_visual(siddur_build.hebrew_codec.encode('תשפ"ז'))


def test_monkey_c_source_lists_labels_by_number_with_a_year_offset():
    source = siddur_build.hebrew_labels.monkey_c_source()
    assert "const FIRST_YEAR = 5786;" in source
    assert "const DAYS = [" in source and "const MONTHS = [" in source and "const YEARS = [" in source
