import pytest

import siddur_build.hebrew_codec


def test_letters_and_marks_become_one_code_each():
    assert siddur_build.hebrew_codec.encode("שָׁלוֹם") == "ZmiMFjN"


def test_mark_order_inside_a_letter_does_not_matter():
    shin_dot_first = "ש\u05C1\u05B8"
    qamats_first = "ש\u05B8\u05C1"
    assert siddur_build.hebrew_codec.encode(shin_dot_first) == siddur_build.hebrew_codec.encode(qamats_first)


def test_dagesh_comes_before_vowel():
    assert siddur_build.hebrew_codec.encode("בְּ") == "Bla"


def test_cantillation_and_meteg_are_dropped():
    assert siddur_build.hebrew_codec.encode("בְּרֵאשִׁ֖ית") == siddur_build.hebrew_codec.encode("בְּרֵאשִׁית")
    assert siddur_build.hebrew_codec.encode("הָֽאָרֶץ") == siddur_build.hebrew_codec.encode("הָאָרֶץ")


def test_qamats_qatan_is_written_as_qamats():
    assert siddur_build.hebrew_codec.encode("כׇּל") == siddur_build.hebrew_codec.encode("כָּל")


def test_maqaf_and_sof_pasuq_become_ascii_punctuation():
    assert siddur_build.hebrew_codec.encode("כׇּל־עַמּוֹ׃") == "LliM-ShOlFj:"


def test_hebrew_geresh_and_gershayim_become_quotes():
    assert siddur_build.hebrew_codec.encode("ה׳ ר״ח") == "E' Y\"H"


def test_plain_punctuation_digits_and_space_are_kept():
    assert siddur_build.hebrew_codec.encode("א, ב. (12)") == "A, B. (12)"


def test_unknown_character_is_rejected():
    with pytest.raises(siddur_build.hebrew_codec.UnknownCharacter):
        siddur_build.hebrew_codec.encode("שלום x")


def test_every_code_maps_back_to_its_hebrew_character():
    assert siddur_build.hebrew_codec.hebrew_for("Z") == "ש"
    assert siddur_build.hebrew_codec.hebrew_for("@") == "ת"
    assert siddur_build.hebrew_codec.hebrew_for("i") == "\u05B8"


def test_marks_are_known_as_zero_width():
    assert siddur_build.hebrew_codec.is_mark("i")
    assert not siddur_build.hebrew_codec.is_mark("Z")
    assert not siddur_build.hebrew_codec.is_mark(" ")


def test_invisible_joiners_and_direction_marks_are_dropped():
    assert siddur_build.hebrew_codec.encode("ש\u200Dל\u200Fם") == siddur_build.hebrew_codec.encode("שלם")
