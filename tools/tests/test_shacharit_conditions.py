import json
import pathlib

import pytest

import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.sefaria_text
import siddur_build.segment_search
import siddur_build.shacharit_conditions
import siddur_build.weekday_conditions

SOURCES = pathlib.Path(__file__).resolve().parent.parent / "sources"
ALL_PLANS = {**siddur_build.shacharit_conditions.PLANS, **siddur_build.weekday_conditions.PLANS}


def _planned(name):
    record = json.loads((SOURCES / f"{name}.json").read_text(encoding="utf-8"))
    segments = list(siddur_build.sefaria_text.flatten(record["text"]))
    return siddur_build.conditional_text.apply_plan(segments, ALL_PLANS[name])


def _condition_of(paragraphs, words):
    matches = [p for p in paragraphs if words in siddur_build.segment_search.plain(p)]
    assert len(matches) == 1, words
    return matches[0].condition


@pytest.mark.parametrize("name", sorted(name for name in ALL_PLANS if not name.endswith("_afterword")))
def test_every_plan_finds_all_its_markers_in_the_downloaded_text(name):
    assert _planned(name)


def test_each_weekday_psalm_is_said_on_its_day_even_when_a_special_psalm_is_added():
    paragraphs = _planned("shacharit_song_of_the_day")
    sunday = _condition_of(paragraphs, "לדוד מזמור ליהוה הארץ ומלואה")
    assert sunday == siddur_build.day_conditions.condition(all=["SUNDAY"])


def test_the_psalm_of_a_special_day_is_said_only_on_that_day():
    paragraphs = _planned("shacharit_song_of_the_day")
    chanukah = _condition_of(paragraphs, "שירחנכת הבית")
    assert chanukah == siddur_build.day_conditions.condition(all=["CHANUKAH"])


def test_the_mourners_psalm_waits_for_a_flag_that_nothing_sets_yet():
    paragraphs = _planned("shacharit_song_of_the_day")
    mourners = _condition_of(paragraphs, "שמעוזאת כלהעמים")
    assert mourners == siddur_build.day_conditions.condition(all=["MOURNER_HOUSE"])


def test_the_kaddish_after_the_psalm_is_said_every_day():
    paragraphs = _planned("shacharit_song_of_the_day")
    kaddish = [p for p in paragraphs if "יהא שלמא רבא" in siddur_build.segment_search.plain(p)]
    assert kaddish and all(isinstance(p, str) for p in kaddish)


def test_the_supplication_before_the_torah_depends_on_whether_tachanun_is_said():
    paragraphs = _planned("shacharit_torah_reading")
    with_tachanun = _condition_of(paragraphs, "אל ארך אפים ורב חסד")
    without_tachanun = _condition_of(paragraphs, "יהי יהוה אלהינו עמנו")
    assert with_tachanun == siddur_build.day_conditions.condition(none=["NO_TACHANUN"])
    assert without_tachanun == siddur_build.day_conditions.condition(all=["NO_TACHANUN"])


def test_the_torah_reading_section_is_limited_to_the_days_the_torah_is_read():
    condition = siddur_build.shacharit_conditions.SECTION_CONDITIONS["shacharit_torah_reading"]
    expected = ["MONDAY", "THURSDAY", "ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT", "CHANUKAH", "PURIM", "PUBLIC_FAST"]
    assert condition == siddur_build.day_conditions.condition(any=expected, none=["PRAYING_ALONE"])
