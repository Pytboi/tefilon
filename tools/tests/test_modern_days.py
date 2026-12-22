import siddur_build.build_app_texts
import siddur_build.day_conditions
import siddur_build.fetch_sources
import siddur_build.hebrew_codec
import siddur_build.musaf_sections
import siddur_build.segment_search
import siddur_build.shacharit_conditions
import siddur_build.weekday_services

CONDITION = siddur_build.day_conditions.condition


def _section_named(sections, title):
    encoded = siddur_build.hebrew_codec.encode(title)
    matches = [section for section in sections if section[0] == encoded]
    assert len(matches) == 1, title
    return matches[0]


def _titles(sections):
    return [section[0] for section in sections]


def _text_of(section):
    return " ".join(getattr(paragraph, "text", paragraph) for paragraph in section[1])


def _encoded(text):
    return siddur_build.hebrew_codec.encode(text)


def test_the_flags_of_the_modern_days_fit_in_a_watch_number():
    names = siddur_build.day_conditions.FLAG_NAMES
    assert len(names) <= 31
    for name in ["ISRAEL_DAY", "ISRAEL_DAY_HALLEL", "YOM_HASHOAH", "PRAYING_ALONE", "NINTH_OF_AV"]:
        assert name in names


def test_flags_nothing_reads_are_gone():
    names = siddur_build.day_conditions.FLAG_NAMES
    for name in ["HOSHANA_RABBA", "NINTH_AV_OR_YOM_KIPPUR", "SHABBAT", "YOM_TOV", "REST_DAY", "MONDAY_THURSDAY"]:
        assert name not in names


def test_hallel_is_also_said_on_independence_day_and_jerusalem_day_when_the_setting_asks_for_it():
    condition = siddur_build.shacharit_conditions.SECTION_CONDITIONS["shacharit_hallel"]
    assert condition == CONDITION(any=["ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT", "CHANUKAH", "ISRAEL_DAY_HALLEL"])


def test_the_blessing_over_the_whole_hallel_is_said_on_the_modern_days():
    plan = siddur_build.shacharit_conditions.HALLEL
    full = CONDITION(any=["CHOL_HAMOED_SUKKOT", "CHANUKAH", "ISRAEL_DAY_HALLEL"])
    assert all(condition == full for _, _, condition in plan.ranges[:5])


def test_the_prayer_for_the_state_follows_the_fast_day_torah_reading_after_the_torah_reading_on_independence_day_and_jerusalem_day():
    sections = siddur_build.build_app_texts.shacharit_sections()
    titles = _titles(sections)
    state = _section_named(sections, "תפילה לשלום המדינה")
    assert state[2] == CONDITION(all=["ISRAEL_DAY"])
    assert titles.index(state[0]) == titles.index(_encoded("קריאת התורה")) + 2


def test_the_prayer_for_the_state_asks_to_bless_the_state():
    state = _section_named(siddur_build.build_app_texts.shacharit_sections(), "תפילה לשלום המדינה")
    assert _encoded("בָּרֵךְ אֶת מְדִינַת יִשְׂרָאֵל") in _text_of(state)


def test_yom_hashoah_has_its_own_section_in_shacharit_and_in_mincha():
    for sections in [siddur_build.build_app_texts.shacharit_sections(), siddur_build.build_app_texts.mincha_sections()]:
        assert _section_named(sections, "יום השואה")[2] == CONDITION(all=["YOM_HASHOAH"])


def test_yom_hashoah_has_the_psalms_the_rabbinate_chose_and_the_memorial_prayer():
    section = _section_named(siddur_build.build_app_texts.mincha_sections(), "יום השואה")
    text = _text_of(section)
    for title in ["תהילים טז", "תהילים יז", "תהילים פג"]:
        assert _encoded(title) in text
    assert _encoded("לְנִשְׁמוֹת שֵׁשֶׁת הַמִּלְיוֹנִים") in text


def test_yom_hashoah_comes_before_the_alenu_of_mincha():
    titles = _titles(siddur_build.build_app_texts.mincha_sections())
    assert titles.index(_encoded("יום השואה")) == titles.index(_encoded("עלינו")) - 1


def test_the_parts_written_by_hand_are_not_fetched_from_sefaria():
    fetched = siddur_build.fetch_sources.SOURCES
    assert "yom_hashoah" not in fetched
    assert "shacharit_state_of_israel" in fetched
