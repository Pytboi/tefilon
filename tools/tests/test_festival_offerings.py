import json
import pathlib

import siddur_build.day_conditions
import siddur_build.festival_offerings
import siddur_build.sefaria_text
import siddur_build.segment_search

SOURCES = pathlib.Path(__file__).resolve().parent.parent / "sources"
SUKKOT_VERSES = [f"פסוק {number}" for number in range(18)]


def _source(name):
    record = json.loads((SOURCES / f"{name}.json").read_text(encoding="utf-8"))
    return list(siddur_build.sefaria_text.flatten(record["text"]))


def test_the_pesach_offerings_are_one_paragraph_for_every_day_of_chol_hamoed_pesach():
    paragraph = siddur_build.festival_offerings.pesach_paragraph(["אחד", "שנים"])
    assert paragraph.text == "אחד שנים"
    assert paragraph.condition == siddur_build.festival_offerings.PESACH_WEEK


def test_each_day_of_sukkot_gets_three_verses_from_the_second_day_on():
    paragraphs = siddur_build.festival_offerings.sukkot_paragraphs(SUKKOT_VERSES)
    assert [paragraph.text for paragraph in paragraphs] == ["פסוק 0 פסוק 1 פסוק 2", "פסוק 3 פסוק 4 פסוק 5", "פסוק 6 פסוק 7 פסוק 8", "פסוק 9 פסוק 10 פסוק 11", "פסוק 12 פסוק 13 פסוק 14", "פסוק 15 פסוק 16 פסוק 17"]


def test_a_sukkot_paragraph_is_said_on_chol_hamoed_sukkot_on_its_own_day_only():
    paragraphs = siddur_build.festival_offerings.sukkot_paragraphs(SUKKOT_VERSES)
    third = siddur_build.day_conditions.both(siddur_build.festival_offerings.SUKKOT_WEEK, siddur_build.day_conditions.condition_for_sukkot_day(3))
    assert paragraphs[1].condition == third


def test_a_sukkot_text_that_is_not_six_days_long_is_refused():
    try:
        siddur_build.festival_offerings.sukkot_paragraphs(SUKKOT_VERSES[:-1])
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_the_downloaded_sukkot_offerings_start_each_day_with_its_number_of_bulls():
    verses = [siddur_build.segment_search.plain(verse) for verse in _source(siddur_build.festival_offerings.SUKKOT_FILE)]
    assert len(verses) == 18
    assert [verses[day * 3].split()[0:3] for day in range(6)] == [["וביום", "השני", "פרים"], ["וביום", "השלישי", "פרים"], ["וביום", "הרביעי", "פרים"], ["וביום", "החמישי", "פרים"], ["וביום", "הששי", "פרים"], ["וביום", "השביעי", "פרים"]]


def test_the_downloaded_pesach_offerings_are_the_daily_musaf_of_the_festival():
    verses = _source(siddur_build.festival_offerings.PESACH_FILE)
    assert len(verses) == 6
    assert siddur_build.segment_search.plain(verses[0]).startswith("והקרבתם")


def test_the_offerings_are_inserted_into_the_chol_hamoed_amida_file():
    assert siddur_build.festival_offerings.AMIDA_FILE == "musaf_chol_hamoed"
