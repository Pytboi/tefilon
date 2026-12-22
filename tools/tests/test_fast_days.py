import json
import pathlib

import siddur_build.build_app_texts
import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.fetch_sources
import siddur_build.hebrew_codec
import siddur_build.sefaria_text
import siddur_build.segment_search
import siddur_build.shacharit_conditions
import siddur_build.weekday_conditions

SOURCES = pathlib.Path(__file__).resolve().parent.parent / "sources"
CONDITION = siddur_build.day_conditions.condition
FAST = CONDITION(all=["PUBLIC_FAST"])
LONG_TEXT_FASTS = CONDITION(all=["PUBLIC_FAST"], any=["FAST_GEDALIAH_OR_TEVET", "SEVENTEEN_TAMMUZ"])
SHORT_TEXT_FASTS = CONDITION(all=["PUBLIC_FAST"], none=["FAST_GEDALIAH_OR_TEVET", "SEVENTEEN_TAMMUZ"])
NINTH_OF_AV = CONDITION(all=["PUBLIC_FAST", "NINTH_OF_AV"])
FASTS_WITH_AVINU_MALKEINU = CONDITION(any=["ASERET_YEMEI_TESHUVA", "FAST_GEDALIAH_OR_TEVET", "FAST_ESTHER", "SEVENTEEN_TAMMUZ"])
PLANS = {**siddur_build.shacharit_conditions.PLANS, **siddur_build.weekday_conditions.PLANS}


def _planned(name):
    record = json.loads((SOURCES / f"{name}.json").read_text(encoding="utf-8"))
    segments = list(siddur_build.sefaria_text.flatten(record["text"]))
    return siddur_build.conditional_text.apply_plan(segments, PLANS[name])


def _index_of(paragraphs, words):
    matches = [index for index, p in enumerate(paragraphs) if siddur_build.segment_search.plain(words) in siddur_build.segment_search.plain(p)]
    assert len(matches) == 1, words
    return matches[0]


def _condition_at(paragraphs, index):
    return getattr(paragraphs[index], "condition", None)


def _condition_of(paragraphs, words):
    return _condition_at(paragraphs, _index_of(paragraphs, words))


def _section_named(sections, title):
    encoded = siddur_build.hebrew_codec.encode(title)
    matches = [section for section in sections if section[0] == encoded]
    assert len(matches) == 1, title
    return matches[0]


def _titles(sections):
    return [section[0] for section in sections]


def test_the_chazan_says_aneinu_with_its_blessing_in_the_repetition_on_every_public_fast():
    for name in ["shacharit_amida", "mincha_amida"]:
        paragraphs = _planned(name)
        rubric = _index_of(paragraphs, "בתענית ציבור השליח ציבור אומר בחזרה")
        blessing = _index_of(paragraphs, "העונה לעמו ישראל בעת צרה")
        assert [_condition_at(paragraphs, index) for index in range(rubric, blessing + 1)] == [FAST] * (blessing - rubric + 1)


def test_the_individual_says_the_short_aneinu_on_the_fast_of_esther_and_the_ninth_of_av():
    for name in ["shacharit_amida", "mincha_amida"]:
        assert _condition_of(_planned(name), "בתענית אומר היחיד עננו") == SHORT_TEXT_FASTS


def test_the_individual_says_the_long_aneinu_on_the_fasts_of_gedaliah_tevet_and_tammuz():
    for name in ["shacharit_amida", "mincha_amida"]:
        assert _condition_of(_planned(name), "נוסח עננו בג") == LONG_TEXT_FASTS


def test_the_amida_of_arvit_has_aneinu_only_for_the_ninth_of_av():
    paragraphs = _planned("arvit_amidah")
    assert _condition_of(paragraphs, "בתשעה באב יש אומרים") == NINTH_OF_AV
    assert not [p for p in paragraphs if siddur_build.segment_search.plain("נוסח עננו בג") in siddur_build.segment_search.plain(p)]


def test_the_priestly_blessing_of_a_fast_day_mincha_is_only_said_on_public_fasts():
    paragraphs = _planned("mincha_amida")
    first = _index_of(paragraphs, "בתענית ציבור כשמתפללים מנחה קטנה")
    last = _index_of(paragraphs, "ואני אברכם")
    assert _condition_at(paragraphs, first - 1) == FAST
    assert [_condition_at(paragraphs, index) for index in range(first - 1, last + 1)] == [FAST] * (last - first + 2)
    assert _condition_at(paragraphs, last + 1) is None


def test_the_torah_reading_of_a_fast_day_has_its_own_section_in_shacharit_and_mincha():
    for sections in [siddur_build.build_app_texts.shacharit_sections(), siddur_build.build_app_texts.mincha_sections()]:
        assert _section_named(sections, "קריאת התורה לתענית")[2] == CONDITION(all=["PUBLIC_FAST"], none=["PRAYING_ALONE"])


def test_the_torah_reading_of_a_fast_day_follows_the_torah_reading_prayers_in_shacharit():
    titles = _titles(siddur_build.build_app_texts.shacharit_sections())
    assert titles.index(siddur_build.hebrew_codec.encode("קריאת התורה לתענית")) == titles.index(siddur_build.hebrew_codec.encode("קריאת התורה")) + 1


def test_the_torah_reading_of_a_fast_day_comes_before_the_amida_in_mincha():
    titles = _titles(siddur_build.build_app_texts.mincha_sections())
    assert titles.index(siddur_build.hebrew_codec.encode("קריאת התורה לתענית")) < titles.index(siddur_build.hebrew_codec.encode("עמידה"))


def test_the_torah_reading_of_a_fast_day_is_fetched_from_the_siddur():
    assert "fast_torah_reading" in siddur_build.fetch_sources.SOURCES


def test_avinu_malkeinu_is_said_on_the_four_fasts_that_are_not_the_ninth_of_av_as_well_as_in_the_ten_days_of_repentance():
    for name in ["shacharit_amida_afterword", "mincha_amida_afterword"]:
        plan = PLANS[name]
        assert plan.ranges[0][2] == FASTS_WITH_AVINU_MALKEINU
    assert siddur_build.weekday_conditions.ADDS_AFTER_AMIDA == CONDITION(any=["ASERET_YEMEI_TESHUVA", "NO_TACHANUN", "FAST_GEDALIAH_OR_TEVET", "FAST_ESTHER", "SEVENTEEN_TAMMUZ"])


def test_nachem_is_said_in_mincha_only_on_the_ninth_of_av():
    paragraphs = _planned("mincha_amida")
    assert _condition_of(paragraphs, "בתשעה באב אומרים") == NINTH_OF_AV
    assert _condition_of(paragraphs, "מנחם ציון בבנין ירושלים") == NINTH_OF_AV
    assert _condition_of(paragraphs, "בונה ירושלים") is None


def test_nothing_of_a_fast_day_is_shown_on_a_day_that_is_not_a_public_fast():
    public_fast = siddur_build.day_conditions.bit("PUBLIC_FAST")
    services = [siddur_build.build_app_texts.shacharit_sections(), siddur_build.build_app_texts.mincha_sections(), siddur_build.build_app_texts.arvit_sections()]
    paragraphs = [paragraph for sections in services for section in sections if len(section) == 2 for paragraph in section[1]]
    for words in ["עננו אבינו עננו", "נחם יהוה אלהינו"]:
        found = [paragraph for paragraph in paragraphs if siddur_build.hebrew_codec.encode(words) in _letters(paragraph)]
        assert found, words
        assert all(paragraph.condition.all_mask & public_fast for paragraph in found), words


def _letters(paragraph):
    return "".join(code for code in getattr(paragraph, "text", paragraph) if not siddur_build.hebrew_codec.is_mark(code))
