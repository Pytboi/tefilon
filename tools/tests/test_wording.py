import pytest

import siddur_build.build_app_texts
import siddur_build.hebrew_codec
import siddur_build.wording

WEEKDAY_AMIDAS = [
    (siddur_build.build_app_texts.shacharit_sections, ["עמידה", "חזרת הש\"ץ"]),
    (siddur_build.build_app_texts.mincha_sections, ["עמידה", "חזרת הש\"ץ"]),
    (siddur_build.build_app_texts.arvit_sections, ["עמידה"]),
]
SAID = ["וכל-אויבך וכל-שונאיך", "ומכניע זדים", "ועל זקניהם, ועל פליטת", "קוינו וצפינו כל-היום", "אב הרחמן, חוס רחם עלינו", "חן וחסד צדקה ורחמים"]
NOT_SAID = ["אויביך", "ומכניע מינים"]


def _letters(encoded):
    return "".join(code for code in encoded if not siddur_build.hebrew_codec.is_mark(code))


def _encoded(text):
    return _letters(siddur_build.hebrew_codec.encode(text))


def _text(sections, title):
    paragraphs = next(section[1] for section in sections if _letters(section[0]) == _encoded(title))
    return " ".join(_letters(getattr(paragraph, "text", paragraph)) for paragraph in paragraphs)


def test_every_weekday_amida_and_repetition_uses_the_wording_the_owner_says():
    for service, titles in WEEKDAY_AMIDAS:
        sections = service()
        for title in titles:
            text = _text(sections, title)
            for words in SAID:
                assert _encoded(words) in text, (service, title, words)
            for words in NOT_SAID:
                assert _encoded(words) not in text, (service, title, words)


def test_a_wording_that_is_not_in_the_source_is_an_error():
    with pytest.raises(siddur_build.wording.WordingNotFound):
        siddur_build.wording.adjusted("name", ["a b"], {"name": (("c", "d"),)})


def test_a_text_without_its_own_wording_stays_as_it_is():
    assert siddur_build.wording.adjusted("other", ["a b"], {}) == ["a b"]
