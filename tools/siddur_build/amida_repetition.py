import re

import siddur_build.conditional_text
import siddur_build.segment_search

TITLE = "חזרת הש\"ץ"
SUFFIX = "_repetition"

FIRST_BLESSING = "אלהי אברהם"
LAST_BLESSING = "שים שלום טובה וברכה"
END_OF_LAST_BLESSING = "המברך את עמו ישראל"
BEFORE_KEDUSHA = "מחיה המתים"
AFTER_KEDUSHA = "אתה קדוש ושמך קדוש"
LEADERS_ANEINU = "בתענית ציבור השליח ציבור אומר בחזרה"
AFTER_LEADERS_ANEINU = "רפאנו יהוה ונרפא"
MODIM_OF_THE_CONGREGATION = "מודים דרבנן"
END_OF_MODIM_OF_THE_CONGREGATION = "ברוך אל ההודאות"
PRIESTLY_BLESSING = "ברכת כהנים"
SAID_ONLY_BY_THE_INDIVIDUAL = ("בתענית אומר היחיד עננו", "נוסח עננו בג")
REPEATED_TITLES = ("קדושה", MODIM_OF_THE_CONGREGATION, PRIESTLY_BLESSING)
TITLE_AT_START = re.compile(rf"^(?:<small>)?(?:<b>)?(?:{'|'.join(REPEATED_TITLES)})(?:</b>)?(?:</small>)?\s*(?:<br>\s*)*(?=<small>|$)")


def file_name(amida_file):
    return amida_file + SUFFIX


def split(segments):
    added = _indexes_added_in_the_repetition(segments)
    silent = [segment for index, segment in enumerate(segments) if index not in added]
    return silent, _repetition(segments)


def _repetition(segments):
    first = _index(segments, FIRST_BLESSING)
    last = _index(segments, END_OF_LAST_BLESSING, _index(segments, LAST_BLESSING))
    said_aloud = [segment for segment in segments[first:last + 1] if not _is_said_only_by_the_individual(segment)]
    return [segment for segment in map(_without_title, said_aloud) if siddur_build.segment_search.plain(segment)]


def _indexes_added_in_the_repetition(segments):
    kedusha = range(_index(segments, BEFORE_KEDUSHA) + 1, _index(segments, AFTER_KEDUSHA))
    modim = _index(segments, MODIM_OF_THE_CONGREGATION)
    modim_end = _index(segments, END_OF_MODIM_OF_THE_CONGREGATION, modim)
    priests = range(_index(segments, PRIESTLY_BLESSING, modim_end + 1), _index(segments, LAST_BLESSING))
    return {*kedusha, *range(modim, modim_end + 1), *priests, *_leaders_aneinu(segments)}


def _leaders_aneinu(segments):
    if not any(LEADERS_ANEINU in siddur_build.segment_search.plain(segment) for segment in segments):
        return []
    return range(_index(segments, LEADERS_ANEINU), _index(segments, AFTER_LEADERS_ANEINU))


def _is_said_only_by_the_individual(segment):
    return any(marker in siddur_build.segment_search.plain(segment) for marker in SAID_ONLY_BY_THE_INDIVIDUAL)


def _without_title(segment):
    text = TITLE_AT_START.sub("", siddur_build.segment_search.text_of(segment).strip())
    return segment._replace(text=text) if isinstance(segment, siddur_build.conditional_text.ConditionalParagraph) else text


def _index(segments, marker, start=0):
    return siddur_build.segment_search.index_containing(segments, marker, start)
