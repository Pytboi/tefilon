import re

import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.sefaria_text
import siddur_build.segment_search

FILE = "arvit_omer"
TITLE = "ספירת העומר"

BLESSING = "על ספירת העמר"
FIRST_WORD_OF_THE_COUNT = "היום"
TODAY = "הַיּוֹם "
LINES_PER_NIGHT = 3
WITH_CONGREGATION = siddur_build.day_conditions.condition(none=["PRAYING_ALONE"])
EVERY_NIGHT = siddur_build.day_conditions.condition_for_omer_night(siddur_build.day_conditions.ANY_NIGHT_OF_THE_OMER)


class UnexpectedOmerText(ValueError):
    pass


def segments(source):
    """The blessing, one count for each night (only that night's is shown), and the prayers after it."""
    blessing = siddur_build.segment_search.index_containing(source, BLESSING, 0)
    after = blessing + 1 + LINES_PER_NIGHT * siddur_build.day_conditions.NIGHTS_OF_THE_OMER
    counts = [part for night in range(1, siddur_build.day_conditions.NIGHTS_OF_THE_OMER + 1)
              for part in _count(night, source[blessing + 1 + LINES_PER_NIGHT * (night - 1):])]
    intention, leader = source[1:blessing - 1], source[blessing - 1]
    with_leader = siddur_build.conditional_text.ConditionalParagraph(leader, WITH_CONGREGATION)
    return intention + [with_leader] + [_without_last_word(source[blessing])] + counts + source[after:]


def _count(night, lines):
    count, sefira = lines[1], lines[2]
    if "לעמר" not in siddur_build.segment_search.plain(count):
        raise UnexpectedOmerText(count)
    condition = siddur_build.day_conditions.condition_for_omer_night(night)
    letters_only = siddur_build.sefaria_text.without_nikud(siddur_build.sefaria_text.clean(sefira))
    return [
        siddur_build.conditional_text.ConditionalParagraph(TODAY + count.strip(), condition),
        siddur_build.conditional_text.ConditionalParagraph(f"<small>{letters_only}</small>", condition),
    ]


def _without_last_word(blessing):
    kept, last = re.match(r"(.*)\s(\S+)\s*$", blessing, re.S).groups()
    if siddur_build.segment_search.plain(last) != FIRST_WORD_OF_THE_COUNT:
        raise UnexpectedOmerText(blessing)
    return kept
