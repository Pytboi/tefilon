import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.sefaria_text

AMIDA_FILE = "musaf_chol_hamoed"
PESACH_FILE = "musaf_pesach_offerings"
SUKKOT_FILE = "musaf_sukkot_offerings"
REFS = {PESACH_FILE: "Numbers 28:19-24", SUKKOT_FILE: "Numbers 29:17-34"}
VERSES_PER_SUKKOT_DAY = 3
SUKKOT_DAYS = 6
FIRST_SUKKOT_DAY = 2
AFTER_MARKER = "על ידי משה עבדך"
PESACH_WEEK = siddur_build.day_conditions.condition(all=["CHOL_HAMOED_PESACH"])
SUKKOT_WEEK = siddur_build.day_conditions.condition(all=["CHOL_HAMOED_SUKKOT"])


def pesach_paragraph(verses):
    return siddur_build.conditional_text.ConditionalParagraph(" ".join(verses), PESACH_WEEK)


def sukkot_paragraphs(verses):
    if len(verses) != SUKKOT_DAYS * VERSES_PER_SUKKOT_DAY:
        raise ValueError("expected the verses of six days of Sukkot, got " + str(len(verses)))
    return [_sukkot_paragraph(verses, day) for day in range(FIRST_SUKKOT_DAY, FIRST_SUKKOT_DAY + SUKKOT_DAYS)]


def _sukkot_paragraph(verses, festival_day):
    start = (festival_day - FIRST_SUKKOT_DAY) * VERSES_PER_SUKKOT_DAY
    day = siddur_build.day_conditions.condition_for_sukkot_day(festival_day)
    condition = siddur_build.day_conditions.both(SUKKOT_WEEK, day)
    return siddur_build.conditional_text.ConditionalParagraph(" ".join(verses[start:start + VERSES_PER_SUKKOT_DAY]), condition)
