import pytest

import siddur_build.authored_book
import siddur_build.conditional_text
import siddur_build.day_conditions


def test_each_heading_line_starts_a_section_with_its_text_lines():
    order, texts = siddur_build.authored_book.parse("## כותרת א\nשורה אחת\nשורה שתיים\n## כותרת ב\nעוד")
    assert order == [("כותרת א", "section_0"), ("כותרת ב", "section_1")]
    assert texts == {"section_0": ["שורה אחת", "שורה שתיים"], "section_1": ["עוד"]}


def test_blank_lines_are_ignored():
    _, texts = siddur_build.authored_book.parse("## א\n\nשורה\n\n")
    assert texts["section_0"] == ["שורה"]


def test_a_flag_in_brackets_makes_the_line_conditional_on_it():
    _, texts = siddur_build.authored_book.parse("## א\n[ROSH_CHODESH] זכרנו")
    expected = siddur_build.conditional_text.ConditionalParagraph("זכרנו", siddur_build.day_conditions.condition(all=["ROSH_CHODESH"]))
    assert texts["section_0"] == [expected]


def test_exclamation_means_none_and_question_means_any():
    _, texts = siddur_build.authored_book.parse("## א\n[!REQUEST_RAIN ?PURIM|CHANUKAH] טקסט")
    expected = siddur_build.day_conditions.condition(none=["REQUEST_RAIN"], any=["PURIM", "CHANUKAH"])
    assert texts["section_0"][0].condition == expected


def test_text_before_the_first_heading_is_rejected():
    with pytest.raises(ValueError):
        siddur_build.authored_book.parse("שורה בלי כותרת")


def test_an_unknown_flag_is_rejected():
    with pytest.raises(ValueError):
        siddur_build.authored_book.parse("## א\n[NO_SUCH_FLAG] טקסט")
