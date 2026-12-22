import json
import pathlib

import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.musaf_conditions
import siddur_build.musaf_sections
import siddur_build.prayer_book
import siddur_build.sefaria_text
import siddur_build.segment_search
import siddur_build.shacharit_conditions
import siddur_build.shacharit_sections
import siddur_build.source_trims
import siddur_build.weekday_conditions

SOURCES = pathlib.Path(__file__).resolve().parent.parent / "sources"
CONDITION = siddur_build.day_conditions.condition
PLANS = {**siddur_build.shacharit_conditions.PLANS, **siddur_build.musaf_conditions.PLANS}
FULL_HALLEL = CONDITION(any=["CHOL_HAMOED_SUKKOT", "CHANUKAH", "ISRAEL_DAY_HALLEL"])


def _source_segments(name):
    source = "musaf_rosh_chodesh" if name == "musaf_amida_afterword" else name
    record = json.loads((SOURCES / f"{source}.json").read_text(encoding="utf-8"))
    segments = list(siddur_build.sefaria_text.flatten(record["text"]))
    if name == "musaf_amida_afterword":
        return siddur_build.prayer_book.split_before(segments, siddur_build.musaf_sections.AFTERWORD[2])[1]
    return segments


def _planned(name):
    segments = _source_segments(name)
    return siddur_build.conditional_text.apply_plan(siddur_build.source_trims.trimmed(name, segments), PLANS[name])


def _paragraph_with(paragraphs, words):
    matches = [p for p in paragraphs if words in siddur_build.segment_search.plain(p)]
    assert len(matches) == 1, words
    return matches[0]


def _condition_of(paragraphs, words):
    paragraph = _paragraph_with(paragraphs, words)
    return getattr(paragraph, "condition", None)


def test_hallel_is_said_on_rosh_chodesh_chol_hamoed_and_chanukah():
    condition = siddur_build.shacharit_conditions.SECTION_CONDITIONS["shacharit_hallel"]
    assert condition == CONDITION(any=["ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT", "CHANUKAH", "ISRAEL_DAY_HALLEL"])


def test_the_two_psalms_that_half_hallel_skips_are_only_in_the_full_hallel():
    paragraphs = _planned("shacharit_hallel")
    assert _condition_of(paragraphs, "לא לנו יהוה לא לנו") == FULL_HALLEL
    assert _condition_of(paragraphs, "אהבתי כיישמע") == FULL_HALLEL


def test_the_rest_of_the_psalms_are_in_the_half_hallel_too():
    paragraphs = _planned("shacharit_hallel")
    for words in ["הללויה הללו עבדי יהוה", "בצאת ישראל ממצרים", "יהוה זכרנו יברך", "מהאשיב ליהוה", "הללו אתיהוה כלגוים", "יאמרנא ישראל כי לעולם חסדו", "מןהמצר קראתי יה", "אודך כי עניתני"]:
        assert _condition_of(paragraphs, words) is None, words


def test_the_blessing_the_permission_and_the_closing_blessing_belong_to_the_full_hallel_only():
    paragraphs = _planned("shacharit_hallel")
    assert _condition_of(paragraphs, "ברשות מורי ורבותי") == FULL_HALLEL
    assert _condition_of(paragraphs, "לגמור את ההלל") == FULL_HALLEL
    assert _condition_of(paragraphs, "יהללוך יהוה אלהינו כל מעשיך") == FULL_HALLEL


def test_on_chanukah_only_the_half_kaddish_is_said_after_hallel():
    paragraphs = _planned("shacharit_hallel")
    without_chanukah = CONDITION(none=["CHANUKAH"])
    assert _condition_of(paragraphs, "תתקבל צלותנא") == without_chanukah
    assert _condition_of(paragraphs, "יהא שלמא רבא") == without_chanukah
    assert _condition_of(paragraphs, "יתגדל ויתקדש") is None


def test_the_rubric_lines_of_the_hallel_are_not_shown():
    texts = " ".join(siddur_build.segment_search.plain(p) for p in _planned("shacharit_hallel"))
    assert "בימים שאין גומרים" not in texts
    assert "בימים שגומרים" not in texts


def test_the_sukkot_offering_verses_come_from_the_day_numbers_not_from_the_siddur_text():
    paragraphs = _planned("musaf_chol_hamoed")
    texts = " ".join(siddur_build.segment_search.plain(p) for p in paragraphs)
    assert "מוסף לשלש רגלים" not in texts
    assert "שבועות" not in texts.replace("חג השבועות ובחג הסכות", "")


def test_the_festival_musaf_keeps_only_pesach_and_sukkot_wording_each_on_its_own_days():
    paragraphs = _planned("musaf_chol_hamoed")
    assert _condition_of(paragraphs, "חג המצות הזה, את יום מקרא קדש הזה, זמן חרותנו") == CONDITION(all=["CHOL_HAMOED_PESACH"])
    assert _condition_of(paragraphs, "חג הסכות הזה, את יום מקרא קדש הזה, זמן שמחתנו") == CONDITION(all=["CHOL_HAMOED_SUKKOT"])


def test_the_festival_musaf_has_neither_the_shabbat_text_nor_the_yom_tov_kedusha():
    texts = " ".join(siddur_build.segment_search.plain(p) for p in _planned("musaf_chol_hamoed"))
    assert "רצה נא במנוחתנו" not in texts
    assert "שואלים איה מקום כבודו" not in texts
    assert "ממקומו הוא יפן ברחמיו" not in texts
    assert "כתר יתנו לך" in texts


def test_rosh_chodesh_musaf_adds_the_leap_year_pardon_and_the_chanukah_thanks_only_on_their_days():
    paragraphs = _planned("musaf_rosh_chodesh")
    assert _condition_of(paragraphs, "ולכפרת פשע") == CONDITION(all=["LEAP_YEAR"])
    assert _condition_of(paragraphs, "על הנסים ועל הפרקן") == CONDITION(all=["CHANUKAH"])
    assert _condition_of(paragraphs, "בימי מתתיה") == CONDITION(all=["CHANUKAH"])


def test_rosh_chodesh_musaf_follows_the_season_for_the_rain_and_dew_words():
    paragraphs = _planned("musaf_rosh_chodesh")
    assert _condition_of(paragraphs, "מוריד הטל") == CONDITION(all=["MORID_HATAL"])
    assert _condition_of(paragraphs, "משיב הרוח ומוריד הגשם") == CONDITION(none=["MORID_HATAL"])


def test_the_second_kaddish_after_rosh_chodesh_musaf_is_for_rosh_chodesh_only():
    paragraphs = _planned("musaf_amida_afterword")
    assert _condition_of(paragraphs, "יהא שלמא רבא") == CONDITION(all=["ROSH_CHODESH"])
    assert _condition_of(paragraphs, "יהי שם יהוה מברך") is None


def test_the_musaf_song_of_the_day_keeps_the_weekday_psalms_and_the_mourners_psalm_only():
    paragraphs = _planned("musaf_song_of_the_day")
    texts = " ".join(siddur_build.segment_search.plain(p) for p in paragraphs)
    assert _condition_of(paragraphs, "גדול יהוה ומהלל מאד") == CONDITION(all=["MONDAY"])
    assert _condition_of(paragraphs, "שמעוזאת כלהעמים") == CONDITION(all=["MOURNER_HOUSE"])
    assert "שירחנכת הבית" not in texts
    assert "אלדמילך" not in texts


def test_the_musaf_book_is_for_the_days_with_a_musaf_and_the_shacharit_gives_up_what_follows_it():
    musaf = siddur_build.musaf_conditions.SECTION_CONDITIONS
    shacharit = siddur_build.shacharit_conditions.SECTION_CONDITIONS
    assert musaf["musaf_rosh_chodesh"] == CONDITION(all=["ROSH_CHODESH"])
    assert musaf["shacharit_alenu"] == siddur_build.musaf_conditions.MUSAF_DAYS
    assert shacharit["shacharit_alenu"] == CONDITION(none=["ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT"])
    assert shacharit["shacharit_song_of_the_day"] == CONDITION(none=["CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT"])


def test_the_vidui_is_said_only_on_days_with_tachanun():
    assert siddur_build.shacharit_conditions.SECTION_CONDITIONS["shacharit_vidui"] == CONDITION(none=["NO_TACHANUN"])


def test_the_note_that_hallel_is_said_after_the_amida_is_gone_because_hallel_has_its_own_section():
    plan = siddur_build.weekday_conditions.PLANS["shacharit_amida_afterword"]
    assert siddur_build.shacharit_sections.AMIDA_AFTERWORD_FROM in plan.dropped


def test_the_part_after_the_shacharit_amida_no_longer_needs_rosh_chodesh_to_show():
    condition = siddur_build.weekday_conditions.SECTION_CONDITIONS["shacharit_amida_afterword"]
    assert condition == siddur_build.weekday_conditions.ADDS_AFTER_AMIDA
