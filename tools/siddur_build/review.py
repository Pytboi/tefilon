"""Writes the whole text of the app as readable Hebrew, so that every change of a prayer shows up in the diff.

python3 -m siddur_build.review
"""
import pathlib

import siddur_build.build_app_texts
import siddur_build.day_conditions
import siddur_build.hebrew_codec
import siddur_build.note_markup

REVIEW = pathlib.Path(__file__).resolve().parents[1] / "review"
OUTLINE = "headings_by_day"
BOOKS = {
    "shacharit": siddur_build.build_app_texts.shacharit_sections,
    "musaf": siddur_build.build_app_texts.musaf_sections,
    "mincha": siddur_build.build_app_texts.mincha_sections,
    "arvit": siddur_build.build_app_texts.arvit_sections,
    "shaat_hadechak": siddur_build.build_app_texts.shaat_hadechak_sections,
    "blessings": siddur_build.build_app_texts.blessings_sections,
    "tehillim": siddur_build.build_app_texts.tehillim_sections,
}
KINDS = {
    siddur_build.note_markup.PRAYER: "",
    siddur_build.note_markup.NOTE: "(note) ",
    siddur_build.note_markup.ESSENTIAL_NOTE: "(essential note) ",
    siddur_build.note_markup.SUBHEADING: "## ",
}
WINTER, SUMMER = ["REQUEST_RAIN"], ["MORID_HATAL"]
DAYS = {
    "Sunday in the winter": ["SUNDAY", *WINTER],
    "Monday in the winter": ["MONDAY", *WINTER],
    "Tuesday in the summer": ["TUESDAY", *SUMMER],
    "Friday in the summer": ["FRIDAY", *SUMMER],
    "Monday, praying alone": ["MONDAY", "PRAYING_ALONE", *WINTER],
    "Sunday, after Shabbat": ["SUNDAY", "MOTZEI_SHABBAT_YOM_TOV", *WINTER],
    "Rosh Chodesh": ["TUESDAY", "ROSH_CHODESH", "NO_TACHANUN", *WINTER],
    "Chol Hamoed Pesach": ["TUESDAY", "CHOL_HAMOED_PESACH", "NO_TACHANUN", *SUMMER],
    "Chol Hamoed Sukkot": ["TUESDAY", "CHOL_HAMOED_SUKKOT", "NO_TACHANUN", *SUMMER],
    "Chanukah": ["TUESDAY", "CHANUKAH", "NO_TACHANUN", *WINTER],
    "Purim": ["TUESDAY", "PURIM", "NO_TACHANUN", *WINTER],
    "Ten days of repentance": ["TUESDAY", "ASERET_YEMEI_TESHUVA", *SUMMER],
    "Fast of the tenth of Tevet": ["TUESDAY", "PUBLIC_FAST", "FAST_GEDALIAH_OR_TEVET", *WINTER],
    "Ninth of Av": ["TUESDAY", "PUBLIC_FAST", "NINTH_OF_AV", "NO_TACHANUN", *SUMMER],
    "Night of the omer": ["TUESDAY", *SUMMER],
}
OMER_NIGHTS = {"Night of the omer": 33}


def is_met(condition, flags, omer_night=0):
    if condition is None:
        return True
    is_night = condition.omer_day in (0, omer_night) or (condition.omer_day == siddur_build.day_conditions.ANY_NIGHT_OF_THE_OMER and omer_night > 0)
    has_any = not condition.any_mask or flags & condition.any_mask != 0
    return flags & condition.all_mask == condition.all_mask and has_any and not flags & condition.none_mask and is_night


def files():
    texts = {name: book_text(sections()) for name, sections in BOOKS.items()}
    return {**texts, OUTLINE: outline()}


def book_text(sections):
    lines = []
    for section in sections:
        title, paragraphs, condition = (*section, None)[:3]
        lines += ["", f"# {_hebrew(title)}{condition_name(condition)}", ""]
        lines += [f"{KINDS[_kind(part)]}{_hebrew(getattr(part, 'text', part))}{condition_name(getattr(part, 'condition', None))}" for part in paragraphs]
    return "\n".join(lines).strip() + "\n"


def condition_name(condition):
    if condition is None:
        return ""
    groups = [("all of", condition.all_mask), ("one of", condition.any_mask), ("not", condition.none_mask)]
    parts = [f"{name} {', '.join(_flags_in(mask))}" for name, mask in groups if mask]
    if condition.omer_day == siddur_build.day_conditions.ANY_NIGHT_OF_THE_OMER:
        parts.append("any night of the omer")
    elif condition.omer_day:
        parts.append(f"night {condition.omer_day} of the omer")
    return f"  [{'; '.join(parts)}]"


def outline():
    lines = []
    for day, names in DAYS.items():
        flags = sum(siddur_build.day_conditions.bit(name) for name in names)
        for book in [name for name in BOOKS if name != "tehillim"]:
            lines += ["", f"=== {day}: {book}"] + _shown_headings(BOOKS[book](), flags, OMER_NIGHTS.get(day, 0))
    return "\n".join(lines).strip() + "\n"


def write():
    REVIEW.mkdir(exist_ok=True)
    for name, text in files().items():
        (REVIEW / f"{name}.txt").write_text(text, encoding="utf-8", newline="\n")


def _shown_headings(sections, flags, omer_night):
    shown = []
    for section in sections:
        title, paragraphs, condition = (*section, None)[:3]
        if is_met(condition, flags, omer_night):
            shown.append(f"# {_hebrew(title)}")
            shown += [f"  - {_hebrew(part.text)}" for part in paragraphs
                      if _kind(part) == siddur_build.note_markup.SUBHEADING and is_met(part.condition, flags, omer_night)]
    return shown


def _kind(part):
    return getattr(part, "kind", siddur_build.note_markup.PRAYER)


def _flags_in(mask):
    return [name for name in siddur_build.day_conditions.FLAG_NAMES if mask & siddur_build.day_conditions.bit(name)]


def _hebrew(encoded):
    return "".join(siddur_build.hebrew_codec.HEBREW_FOR_CODE.get(code, code) for code in encoded)


if __name__ == "__main__":
    write()
