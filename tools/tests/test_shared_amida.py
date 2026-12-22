"""The weekday amida stands in three sources. A correction of one has to reach the others."""
import siddur_build.day_conditions
import siddur_build.hebrew_codec
import siddur_build.review

AMIDA = siddur_build.hebrew_codec.encode("עמידה")


def _amida(book, *names):
    flags = sum(siddur_build.day_conditions.bit(name) for name in names)
    paragraphs = next(section[1] for section in siddur_build.review.BOOKS[book]() if section[0] == AMIDA)
    shown = [part for part in paragraphs if siddur_build.review.is_met(getattr(part, "condition", None), flags) and getattr(part, "kind", "prayer") == "prayer"]
    return " ".join(getattr(part, "text", part) for part in shown)


def _words_of_the_blessings(book, *names):
    words = _amida(book, *names)
    letters = "".join(code for code in words if not siddur_build.hebrew_codec.is_mark(code))
    start = letters.index(siddur_build.hebrew_codec.encode("אדני שפתי תפתח"))
    end = letters.index(siddur_build.hebrew_codec.encode("וכשנים קדמוניות"))
    return letters[start:end].split()


def test_the_weekday_amida_is_the_same_in_the_three_prayers():
    for days in [["TUESDAY", "REQUEST_RAIN"], ["TUESDAY", "MORID_HATAL"], ["TUESDAY", "ROSH_CHODESH", "REQUEST_RAIN"],
                 ["TUESDAY", "CHOL_HAMOED_PESACH", "MORID_HATAL"], ["TUESDAY", "CHANUKAH", "REQUEST_RAIN"], ["TUESDAY", "ASERET_YEMEI_TESHUVA", "MORID_HATAL"]]:
        shacharit = _words_of_the_blessings("shacharit", *days)
        assert len(shacharit) > 700
        assert _words_of_the_blessings("mincha", *days) == shacharit, days
        assert _words_of_the_blessings("arvit", *days) == shacharit, days
