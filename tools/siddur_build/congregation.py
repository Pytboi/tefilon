import collections
import re

import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.note_markup
import siddur_build.segment_search

Group = collections.namedtuple("Group", "title first last")

WITH_CONGREGATION = siddur_build.day_conditions.condition(none=["PRAYING_ALONE"])

KADDISH_OPENING = "יתגדל ויתקדש שמה רבא"
KADDISH_CONTINUATIONS = ("על ישראל ועל רבנן", "תתקבל צלותנא", "יהא שלמא רבא", "יפסע שלש פסיעות", "עושה שלום במרומיו")
KADDISH_TITLES = [("על ישראל ועל רבנן", "קדיש על ישראל"), ("תתקבל צלותנא", "קדיש תתקבל"), ("יהא שלמא רבא", "קדיש יהא שלמא")]
HALF_KADDISH = "חצי קדיש"
KADDISH = "קדיש"

BARCHU_CALL = "ברכו את יהוה המברך"
BARCHU_ANSWER = "ברוך יהוה המברך לעולם ועד"
BARCHU = "ברכו"

TRAILING_LEADER_RUBRIC = re.compile(r"(?:<br>\s*)+(?=<small>(?:וחוזר החזן|ואחר כך אומר הש))")
THIRTEEN_ATTRIBUTES = ["אל ארך אפים אתה ובעל הרחמים", "ויעבר יהוה עלפניו"]
SAID_ONLY_WITH_A_CONGREGATION = {
    "shacharit_shema": ["וחוזר החזן"],
    "arvit_shema": ["וחוזר החזן"],
    "shacharit_amida_afterword": ["ואחר כך אומר הש"],
    "mincha_amida_afterword": ["ואחר כך אומר הש"],
    "shacharit_vidui": THIRTEEN_ATTRIBUTES + ["אל מלך יושב על כסא רחמים"],
    "mincha_vidui": THIRTEEN_ATTRIBUTES,
    "shacharit_hallel": ["ברשות מורי ורבותי", "והחזן מברך ואחר כך הציבור"],
    "shacharit_uva_letzion": ["ומחזירין את ספר התורה", "יהללו אתשם יהוה"],
}


def marked(name, segments):
    separated = [piece for segment in segments for piece in _without_trailing_rubric(segment)]
    limited = _limited(separated, SAID_ONLY_WITH_A_CONGREGATION.get(name, []))
    return _with_groups(limited)


def subheading(title, condition):
    return siddur_build.conditional_text.ConditionalParagraph(title, condition, siddur_build.note_markup.SUBHEADING)


def restricted(segment, condition):
    if isinstance(segment, siddur_build.conditional_text.ConditionalParagraph):
        return segment._replace(condition=siddur_build.day_conditions.both(segment.condition, condition))
    return siddur_build.conditional_text.ConditionalParagraph(segment, condition)


def condition_of(segment):
    return getattr(segment, "condition", None)


def _without_trailing_rubric(segment):
    pieces = TRAILING_LEADER_RUBRIC.split(siddur_build.segment_search.text_of(segment))
    if len(pieces) == 1:
        return [segment]
    return [segment._replace(text=piece) if condition_of(segment) else piece for piece in pieces]


def _limited(segments, markers):
    plain = [siddur_build.segment_search.plain(segment) for segment in segments]
    for marker in markers:
        if not any(marker in text for text in plain):
            raise siddur_build.segment_search.MarkerNotFound(marker)
    return [restricted(segment, WITH_CONGREGATION) if any(marker in text for marker in markers) else segment
            for segment, text in zip(segments, plain)]


def _with_groups(segments):
    result, position = [], 0
    for group in _groups(segments):
        members = segments[group.first:group.last + 1]
        result += segments[position:group.first]
        result.append(subheading(group.title, siddur_build.day_conditions.both(_opening_condition(members), WITH_CONGREGATION)))
        result += [restricted(member, WITH_CONGREGATION) for member in members]
        position = group.last + 1
    return result + segments[position:]


def _opening_condition(members):
    opening = [member for member in members if _opens_a_group(siddur_build.segment_search.plain(member))]
    return condition_of(opening[0])


def _opens_a_group(text):
    return text.startswith(KADDISH_OPENING) or BARCHU_CALL in text


def _groups(segments):
    plain = [siddur_build.segment_search.plain(segment) for segment in segments]
    groups = []
    for index, text in enumerate(plain):
        if text.startswith(KADDISH_OPENING):
            groups.append(_kaddish(segments, plain, index))
        elif BARCHU_CALL in text:
            groups.append(Group(BARCHU, index, _last_following(plain, index, lambda following: BARCHU_ANSWER in following)))
    return groups


def _kaddish(segments, plain, opening):
    last = _last_following(plain, opening, lambda following: following.startswith(KADDISH_CONTINUATIONS))
    first = opening - 1 if opening > 0 and _announces_kaddish(segments[opening - 1]) else opening
    return Group(_kaddish_title(segments[opening:last + 1], plain[opening:last + 1]), first, last)


def _announces_kaddish(segment):
    return KADDISH in siddur_build.segment_search.plain(segment) and siddur_build.note_markup.kind_of(siddur_build.segment_search.text_of(segment)) != siddur_build.note_markup.PRAYER


def _kaddish_title(members, plain):
    if len({condition_of(member) for member in members}) > 1:
        return KADDISH
    return next((title for marker, title in KADDISH_TITLES if any(text.startswith(marker) for text in plain)), HALF_KADDISH)


def _last_following(plain, start, belongs):
    last = start
    while last + 1 < len(plain) and belongs(plain[last + 1]):
        last += 1
    return last
