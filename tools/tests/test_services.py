import siddur_build.build_app_texts
import siddur_build.day_conditions
import siddur_build.hebrew_codec
import siddur_build.musaf_conditions
import siddur_build.musaf_sections
import siddur_build.prayer_book
import siddur_build.sefaria_text


def _titles(sections):
    return [section[0] for section in sections]


def test_shacharit_builds_every_section_including_the_part_after_the_amida():
    sections = siddur_build.build_app_texts.shacharit_sections()
    assert len(sections) == 26
    assert any(len(section) == 3 for section in sections)


def test_mincha_builds_its_eight_sections_with_a_conditional_part_after_the_amida():
    sections = siddur_build.build_app_texts.mincha_sections()
    assert len(sections) == 8
    assert len(sections[4]) == 3


def test_arvit_builds_its_four_sections():
    assert len(siddur_build.build_app_texts.arvit_sections()) == 4


def test_the_part_after_the_amida_is_only_shown_when_it_has_something_to_add():
    sections = siddur_build.build_app_texts.mincha_sections()
    condition = sections[4][2]
    assert condition.any_mask != 0


def _section_named(sections, title):
    encoded = siddur_build.hebrew_codec.encode(title)
    return [section for section in sections if section[0] == encoded][0]


def _own_ending_first_line():
    text = (siddur_build.build_app_texts.SOURCES / "elokai_netzor.txt").read_text(encoding="utf-8")
    line = siddur_build.prayer_book.lines_of(text)[0]
    return siddur_build.hebrew_codec.encode(siddur_build.sefaria_text.clean(line))


def _texts(section):
    return [getattr(paragraph, "text", paragraph) for paragraph in section[1]]


def test_the_musaf_book_starts_with_a_heading_for_days_without_a_musaf():
    sections = siddur_build.build_app_texts.musaf_sections()
    assert sections[0][0] == siddur_build.hebrew_codec.encode(siddur_build.musaf_sections.NO_MUSAF_TITLE)
    assert sections[0][1] == []
    assert sections[0][2] == siddur_build.musaf_conditions.NO_MUSAF_DAY


def test_every_other_section_of_the_musaf_book_has_a_condition():
    sections = siddur_build.build_app_texts.musaf_sections()
    assert len(sections) == 11
    assert all(len(section) == 3 and section[2] is not None for section in sections)


def test_both_musaf_amidot_end_with_the_users_own_ending():
    sections = siddur_build.build_app_texts.musaf_sections()
    for title in ["מוסף לראש חודש", "מוסף לחול המועד"]:
        assert any(siddur_build.hebrew_codec.without_marks(_own_ending_first_line()) in text for text in _texts(_section_named(sections, title)))


def test_the_amida_of_chol_hamoed_has_the_offerings_of_each_day_of_sukkot_in_its_place():
    section = _section_named(siddur_build.build_app_texts.musaf_sections(), "מוסף לחול המועד")
    day_conditions = [p.condition for p in section[1] if getattr(p, "condition", None) is not None and _has_day_bit(p.condition)]
    assert len(set(day_conditions)) == 6


def _has_day_bit(condition):
    bits = sum(siddur_build.day_conditions.bit(name) for name in siddur_build.day_conditions.SUKKOT_DAY_BITS)
    return (condition.all_mask | condition.none_mask) & bits != 0


def test_the_pesach_offerings_are_said_on_chol_hamoed_pesach_only():
    section = _section_named(siddur_build.build_app_texts.musaf_sections(), "מוסף לחול המועד")
    pesach = siddur_build.day_conditions.condition(all=["CHOL_HAMOED_PESACH"])
    assert len([p for p in section[1] if getattr(p, "condition", None) == pesach]) >= 2


def test_the_shacharit_vidui_hallel_and_the_closing_prayers_have_their_conditions():
    sections = siddur_build.build_app_texts.shacharit_sections()
    for title in ["וידוי", "הלל", "שיר של יום", "קוה", "עלינו"]:
        assert _section_named(sections, title)[2] is not None


def test_the_home_menu_has_a_label_for_the_musaf_book():
    assert siddur_build.build_app_texts.UI_LABELS["MUSAF"] == "מוסף"


def _met(condition, flags):
    return (flags & condition.all_mask) == condition.all_mask and (not condition.any_mask or flags & condition.any_mask) and not flags & condition.none_mask


def _sukkot_flags(festival_day):
    number = festival_day - 2
    names = [name for index, name in enumerate(siddur_build.day_conditions.SUKKOT_DAY_BITS) if number >> index & 1]
    return sum(siddur_build.day_conditions.bit(name) for name in names + ["CHOL_HAMOED_SUKKOT"])


def test_on_each_day_of_chol_hamoed_sukkot_exactly_that_days_offerings_are_shown():
    section = _section_named(siddur_build.build_app_texts.musaf_sections(), "מוסף לחול המועד")
    offerings = [p.condition for p in section[1] if getattr(p, "condition", None) is not None and _has_day_bit(p.condition)]
    for festival_day in range(2, 8):
        assert len([c for c in offerings if _met(c, _sukkot_flags(festival_day))]) == 1
