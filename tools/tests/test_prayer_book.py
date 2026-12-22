import pytest

import siddur_build.day_conditions
import siddur_build.hebrew_codec
import siddur_build.note_markup
import siddur_build.prayer_book


def test_paragraphs_are_cleaned_and_encoded():
    paragraphs = siddur_build.prayer_book.paragraphs(["<b>שָׁלוֹם</b> {פ}"])
    assert paragraphs == [siddur_build.hebrew_codec.encode("שָׁלוֹם")]


def test_empty_segments_are_skipped():
    assert siddur_build.prayer_book.paragraphs(["{פ}", "  ", "א"]) == ["A"]


def test_cantillation_is_dropped_by_encoding():
    assert siddur_build.prayer_book.paragraphs(["בְּרֵאשִׁ֖ית"]) == siddur_build.prayer_book.paragraphs(["בְּרֵאשִׁית"])


def test_sections_follow_the_given_order_with_encoded_titles():
    texts = {"first": ["א"], "second": ["ב"]}
    order = [("בב", "second"), ("אא", "first")]
    sections = siddur_build.prayer_book.build_sections(order, texts)
    assert sections == [("BB", ["B"]), ("AA", ["A"])]


def test_sections_keep_every_segment_of_a_part():
    sections = siddur_build.prayer_book.build_sections([("א", "p")], {"p": ["א", "ב"]})
    assert sections == [("A", ["A", "B"])]


def test_segments_from_marker_to_marker_are_replaced():
    segments = ["one", "start here", "middle", "stop here", "after"]
    result = siddur_build.prayer_book.replace_between(segments, "start", "stop", ["new"])
    assert result == ["one", "new", "after"]


def test_replacing_fails_loudly_when_a_marker_is_missing():
    with pytest.raises(siddur_build.prayer_book.MarkerNotFound):
        siddur_build.prayer_book.replace_between(["a", "b"], "a", "missing", ["x"])


def test_replacement_text_becomes_one_paragraph_per_line():
    assert siddur_build.prayer_book.lines_of("א\n\nב\n") == ["א", "ב"]


def test_markers_match_regardless_of_nikud_and_cantillation():
    segments = ["אחד", "יִֽהְי֥וּ לְרָצ֨וֹן", "סוף", "הסוף"]
    assert siddur_build.prayer_book.replace_between(segments, "יהיו לרצון", "סוף", ["חדש"]) == ["אחד", "חדש", "הסוף"]


def test_segments_split_before_the_first_one_with_the_marker():
    before, after = siddur_build.prayer_book.split_before(["אחד", "שנִים", "שלושה"], "שנים")
    assert before == ["אחד"]
    assert after == ["שנִים", "שלושה"]


def test_splitting_fails_loudly_when_the_marker_is_missing():
    with pytest.raises(siddur_build.prayer_book.MarkerNotFound):
        siddur_build.prayer_book.split_before(["אחד"], "חסר")


def test_a_section_can_carry_the_condition_for_its_days():
    condition = siddur_build.day_conditions.condition(all=["PURIM"])
    sections = siddur_build.prayer_book.build_sections([("א", "p", condition), ("ב", "p")], {"p": ["א"]})
    assert sections == [("A", ["A"], condition), ("B", ["A"])]


def test_new_segments_are_inserted_after_the_segment_with_the_marker():
    result = siddur_build.prayer_book.insert_after(["one", "mark here", "two"], "mark", ["new", "newer"])
    assert result == ["one", "mark here", "new", "newer", "two"]


def test_inserting_fails_loudly_when_the_marker_is_missing():
    with pytest.raises(siddur_build.prayer_book.MarkerNotFound):
        siddur_build.prayer_book.insert_after(["one"], "mark", ["new"])


def test_a_segment_with_a_note_becomes_separate_paragraphs_with_kinds():
    result = siddur_build.prayer_book.paragraphs(["בָּרוּךְ <small>יזהר לומר בכוונה</small> אַתָּה"])
    kinds = [getattr(item, "kind", siddur_build.note_markup.PRAYER) for item in result]
    assert kinds == [siddur_build.note_markup.PRAYER, siddur_build.note_markup.NOTE, siddur_build.note_markup.PRAYER]
