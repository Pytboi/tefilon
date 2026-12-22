import json
import pathlib

import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.sefaria_text
import siddur_build.segment_search
import siddur_build.weekday_conditions

SOURCES = pathlib.Path(__file__).resolve().parent.parent / "sources"
ROSH_CHODESH = siddur_build.day_conditions.condition(all=["ROSH_CHODESH"])


def _planned_barchu():
    record = json.loads((SOURCES / "arvit_barchu.json").read_text(encoding="utf-8"))
    segments = list(siddur_build.sefaria_text.flatten(record["text"]))
    return siddur_build.conditional_text.apply_plan(segments, siddur_build.weekday_conditions.PLANS["arvit_barchu"])


def _condition_of(paragraphs, words):
    matches = [p for p in paragraphs if siddur_build.segment_search.plain(words) in siddur_build.segment_search.plain(p)]
    assert len(matches) == 1, words
    return getattr(matches[0], "condition", None)


def test_the_psalm_barchi_nafshi_is_said_only_on_the_eve_of_rosh_chodesh():
    assert _condition_of(_planned_barchu(), "יהוה אלהי גדלת מאד") == ROSH_CHODESH


def test_the_note_that_introduces_the_psalm_is_shown_only_with_it():
    assert _condition_of(_planned_barchu(), "בליל ראש חודש יש הנוהגים לומר") == ROSH_CHODESH


def test_the_prayer_that_follows_the_psalm_is_said_every_evening():
    assert _condition_of(_planned_barchu(), "לשם יחוד קדשא בריך הוא") is None
