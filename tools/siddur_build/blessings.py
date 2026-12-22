import collections
import re

import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.note_markup
import siddur_build.segment_search

SIDDUR = "Siddur Edot HaMizrach, "
Blessing = collections.namedtuple("Blessing", "title file_name ref")

AFTER_MEAL = "blessing_after_meal"
AL_HAMIHYA = "blessing_al_hamihya"
TRAVELER = "blessing_traveler"
BOOK = [
    Blessing("ברכת המזון", AFTER_MEAL, SIDDUR + "Post Meal Blessing"),
    Blessing("מעין שלוש", AL_HAMIHYA, SIDDUR + "Al Hamihya"),
    Blessing("תפילת הדרך", TRAVELER, SIDDUR + "Assorted Blessings and Prayers, Traveler's Prayer"),
]
WEEKDAYS_ONLY = "<small>הנוסח כאן הוא לימי חול, ראש חודש, חול המועד, חנוכה ופורים, בלי התוספות של שבת ויום טוב</small>"

CONDITION = siddur_build.day_conditions.condition
CHANUKAH = CONDITION(all=["CHANUKAH"])
PURIM = CONDITION(all=["PURIM"])
CHANUKAH_OR_PURIM = CONDITION(any=["CHANUKAH", "PURIM"])
ROSH_CHODESH = CONDITION(all=["ROSH_CHODESH"])
PESACH = CONDITION(all=["CHOL_HAMOED_PESACH"])
SUKKOT = CONDITION(all=["CHOL_HAMOED_SUKKOT"])
CHOL_HAMOED = CONDITION(any=["CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT"])
ROSH_CHODESH_OR_CHOL_HAMOED = CONDITION(any=["ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT"])

# Each marker is found in exactly one prayer line. The instruction printed right before it goes with it.
REMOVED = {
    AFTER_MEAL: [
        "רצה והחליצנו", "בשבועות: חג השבועות", "בראש השנה: הזכרון", "בשמיני עצרת:",
        "ברוך (אתה יהוה, אלהינו מלך העולם), שנתן", "לשבת שבתות למנוחה", "לראש חודש (ו)ראשי חדשים",
        "לראש השנה (ו)ימים טובים", "לשלש רגלים", "מקדש (השבת)",
        "שכלו שבת ומנוחה", "את השנה הזאת לטובה", "יום שכלו טוב",
    ],
    AL_HAMIHYA: ["ורצה והחליצנו", "הזכרון הזה", "חג השבועות הזה", "שמיני חג עצרת"],
}
SHOWN_ON = {
    AFTER_MEAL: [
        ("על הנסים ועל הפרקן", CHANUKAH_OR_PURIM), ("בימי מתתיה", CHANUKAH), ("בימי מרדכי", PURIM),
        ("יעלה ויבא", ROSH_CHODESH_OR_CHOL_HAMOED),
        ("ראש חדש הזה", ROSH_CHODESH), ("חג המצות הזה", PESACH), ("חג הסכות הזה", SUKKOT),
        ("לרחם בו עלינו", ROSH_CHODESH_OR_CHOL_HAMOED),
        ("את החדש הזה לטובה", ROSH_CHODESH), ("סכת דוד הנופלת", SUKKOT), ("יגיענו למועדים", CHOL_HAMOED),
    ],
    AL_HAMIHYA: [("ראש חדש הזה", ROSH_CHODESH), ("חג המצות הזה", PESACH), ("הסכות הזה", SUKKOT)],
}
LINE_BREAK = re.compile(r"(?:\s*<br>\s*)+")
SMALL_TAG = re.compile(r"</?small>")
FESTIVAL_WORD = re.compile(r"<small><small>ביום טוב[^<]*</small>\s*[^<]*</small>")
SABBATH_OR_FESTIVAL_HOST = re.compile(r"\(<small>(?:בשבת|ביו\"ט)</small>[^()]*\)")
SMALL_PARENTHESIS = re.compile(r"<small>(\([^()]*\),?)</small>")
PARENTHESIS = re.compile(r"\([^()]*\)")


class MarkerNotUnique(ValueError):
    pass


def segments(file_name, source):
    parts = [part for segment in source[1:] for part in _lines(segment)]
    for marker in REMOVED.get(file_name, ()):
        first, last = _place(parts, marker)
        parts = parts[:first] + parts[last + 1:]
    for marker, condition in SHOWN_ON.get(file_name, ()):
        first, last = _place(parts, marker)
        parts[first:last + 1] = [siddur_build.conditional_text.ConditionalParagraph(part, condition) for part in parts[first:last + 1]]
    return [WEEKDAYS_ONLY] + parts if file_name in REMOVED else parts


def _place(parts, marker):
    found = [index for index, part in enumerate(parts) if marker in siddur_build.segment_search.plain(part)]
    if len(found) != 1:
        raise MarkerNotUnique(f"{marker} is in {len(found)} lines")
    index = found[0]
    return (index - 1 if index > 0 and _is_instruction(parts[index - 1]) else index), index


def _is_instruction(part):
    text = siddur_build.segment_search.text_of(part)
    return isinstance(part, str) and text.lstrip().startswith("<small>") and siddur_build.note_markup.kind_of(text) != siddur_build.note_markup.PRAYER


def _lines(segment):
    weekday = SABBATH_OR_FESTIVAL_HOST.sub("", FESTIVAL_WORD.sub("", segment))
    in_line = PARENTHESIS.sub(lambda match: SMALL_TAG.sub("", match.group(0)), SMALL_PARENTHESIS.sub(r"\1", weekday))
    return [_balanced(line) for line in LINE_BREAK.split(in_line) if siddur_build.segment_search.plain(line)]


def _balanced(line):
    opened, closed = line.count("<small>"), line.count("</small>")
    return "<small>" * (closed - opened) + line + "</small>" * (opened - closed)
