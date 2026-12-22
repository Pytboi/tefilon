import siddur_build.hebrew_numeral

FILE = "yom_hashoah"
PSALMS = (16, 17, 83)


def segments(chapters, memorial_lines):
    return [segment for number in PSALMS for segment in _psalm(chapters, number)] + memorial_lines


def _psalm(chapters, number):
    return ["תהילים " + siddur_build.hebrew_numeral.of(number)] + list(chapters[number - 1])
