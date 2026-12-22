import pytest

import siddur_build.build_app_texts
import siddur_build.day_conditions
import siddur_build.hebrew_codec

CONDITIONS = siddur_build.day_conditions


def _encoded(text):
    return siddur_build.hebrew_codec.encode(text)


def _counts():
    section = next(section for section in siddur_build.build_app_texts.arvit_sections() if section[0] == _encoded("ספירת העומר"))
    counts = {}
    for paragraph in section[1]:
        condition = getattr(paragraph, "condition", None)
        if paragraph.__class__ is not str and paragraph.kind == "prayer" and condition and condition.omer_day > 0:
            counts.setdefault(condition.omer_day, []).append(paragraph.text)
    return section, counts


def test_every_night_of_the_omer_has_one_count_of_its_own():
    _, counts = _counts()
    assert sorted(counts) == list(range(1, 50))
    assert all(len(texts) == 1 for texts in counts.values())
    assert len({texts[0] for texts in counts.values()}) == 49


def test_the_counts_name_the_days_and_the_weeks():
    _, counts = _counts()
    assert counts[1] == [_encoded("היום יום אחד לעמר:")]
    assert counts[7] == [_encoded("היום שבעה ימים לעמר, שהם שבוע אחד:")]
    assert counts[33] == [_encoded("היום שלשה ושלשים יום לעמר, שהם ארבעה שבועות וחמשה ימים:")]
    assert counts[49] == [_encoded("היום תשעה וארבעים יום לעמר, שהם שבעה שבועות:")]


def test_every_count_matches_its_number_of_weeks_and_days():
    _, counts = _counts()
    weeks = ["", "שבוע אחד", "שני שבועות", "שלשה שבועות", "ארבעה שבועות", "חמשה שבועות", "ששה שבועות", "שבעה שבועות"]
    days = ["", "ויום אחד", "ושני ימים", "ושלשה ימים", "וארבעה ימים", "וחמשה ימים", "וששה ימים"]
    for night in range(7, 50):
        expected = (weeks[night // 7] + " " + days[night % 7]).strip()
        assert counts[night][0].endswith(_encoded(", שהם " + expected + ":")), night


def test_the_omer_section_is_only_shown_on_the_nights_of_the_omer():
    section, _ = _counts()
    assert section[2] == CONDITIONS.condition_for_omer_night(CONDITIONS.ANY_NIGHT_OF_THE_OMER)


def test_the_night_of_a_line_is_kept_when_its_section_is_for_any_night():
    any_night = CONDITIONS.condition_for_omer_night(CONDITIONS.ANY_NIGHT_OF_THE_OMER)
    fifth = CONDITIONS.condition_for_omer_night(5)
    assert CONDITIONS.both(any_night, fifth) == fifth
    assert CONDITIONS.both(fifth, any_night) == fifth
    with pytest.raises(ValueError):
        CONDITIONS.both(fifth, CONDITIONS.condition_for_omer_night(6))


def test_there_is_no_fiftieth_night():
    with pytest.raises(ValueError):
        CONDITIONS.condition_for_omer_night(50)
