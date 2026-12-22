import siddur_build.source_trims


def test_a_source_with_a_trim_ends_before_its_marker():
    segments = ["a", "b", "stop here", "c"]
    trims = {"name": "stop"}
    assert siddur_build.source_trims.trimmed("name", segments, trims) == ["a", "b"]


def test_a_source_without_a_trim_stays_whole():
    assert siddur_build.source_trims.trimmed("other", ["a", "b"], {"name": "stop"}) == ["a", "b"]


def test_the_hallel_ends_before_the_torah_service_that_the_torah_reading_section_already_has():
    assert siddur_build.source_trims.TRIMS["shacharit_hallel"] == "קודם הוצאת ספר תורה אומרים"


def test_the_festival_amida_ends_before_the_rules_for_the_rest_of_the_service():
    assert siddur_build.source_trims.TRIMS["musaf_chol_hamoed"] == "ביום טוב אחרי החזרה אומרים"
