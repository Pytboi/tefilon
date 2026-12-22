"""The files the watch reads, checked against the sections they were built from."""
import json
import re

import pytest

import siddur_build.build_app_texts
import siddur_build.day_conditions
import siddur_build.note_markup
import siddur_build.review
import siddur_build.stored_metrics

TEXT = siddur_build.build_app_texts.RESOURCES / "text"
GENERATED = siddur_build.build_app_texts.GENERATED
NAMES = {"shac": "shacharit", "mus": "musaf", "minch": "mincha", "arv": "arvit", "brach": "blessings", "dech": "shaat_hadechak"}
WIDTH_OF_THE_HEADER = 146
WIDTH_OF_A_MENU_ROW = 205
WIDTHS_OF_THE_SUBTITLES = [155, 185]


def _table(name):
    source = (GENERATED / "Conditions.mc").read_text(encoding="utf-8")
    return json.loads(re.search(rf"const {name} = (\[.*\]);", source).group(1))


CONDITIONS = [siddur_build.day_conditions.Condition(*masks) for masks in zip(_table("ALL"), _table("ANY"), _table("NONE"), _table("OMER_DAY"))]


def _lines(name):
    source = (GENERATED / f"{name.capitalize()}Text.mc").read_text(encoding="utf-8")
    count = len(re.findall(rf"Rez\.JsonData\.{name}_\d+", source))
    lines = [line for index in range(count) for line in json.loads((TEXT / f"{name}_{index}.json").read_text(encoding="ascii"))]
    assert f"return {len(lines)};" in source
    return lines


def _hidden(name, flags, omer_night, show_notes):
    hidden = set()
    for start, end, code in zip(*json.loads((TEXT / f"{name}_runs.json").read_text(encoding="ascii"))):
        condition = CONDITIONS[code // 2 - 1] if code >= 2 else None
        if (code % 2 == 1 and not show_notes) or not siddur_build.review.is_met(condition, flags, omer_night):
            hidden.update(range(start, end))
    return hidden


def _expected(book, flags, omer_night, show_notes):
    text = []
    for section in siddur_build.review.BOOKS[book]():
        title, paragraphs, condition = (*section, None)[:3]
        if not siddur_build.review.is_met(condition, flags, omer_night):
            continue
        text.append(title)
        for part in paragraphs:
            is_hidden_note = getattr(part, "kind", "") == siddur_build.note_markup.NOTE and not show_notes
            if not is_hidden_note and siddur_build.review.is_met(getattr(part, "condition", None), flags, omer_night):
                text.append(getattr(part, "text", part))
    return _letters("".join(text))


def _letters(text):
    return sorted(re.sub(r"[^A-Z@]", "", text))


@pytest.mark.parametrize("show_notes", [True, False])
@pytest.mark.parametrize("name", NAMES)
def test_the_watch_shows_exactly_the_paragraphs_of_the_day(name, show_notes):
    lines = _lines(name)
    for day, names in siddur_build.review.DAYS.items():
        flags = sum(siddur_build.day_conditions.bit(flag) for flag in names)
        night = siddur_build.review.OMER_NIGHTS.get(day, 0)
        hidden = _hidden(name, flags, night, show_notes)
        shown = "".join(line for index, line in enumerate(lines) if index not in hidden)
        assert _letters(shown) == _expected(NAMES[name], flags, night, show_notes), day


@pytest.mark.parametrize("name", [*NAMES, "teh"])
def test_the_subheading_table_points_at_the_subheadings(name):
    lines = _lines(name)
    marked = [index for index, line in enumerate(lines) if line.startswith("$")]
    assert json.loads((TEXT / f"{name}_subs.json").read_text(encoding="ascii")) == marked


def _width(text, table):
    advances = siddur_build.stored_metrics.advances((GENERATED / "GlyphMetrics.mc").read_text(encoding="utf-8"), table)
    return sum(advances[code] for code in text)


def _strings(path, name):
    source = path.read_text(encoding="utf-8")
    listed = re.search(rf"{name}.*?\[(.*)\]", source).group(1)
    return [json.loads(text) for text in re.findall(r'"(?:[^"\\]|\\.)*"', listed)]


@pytest.mark.parametrize("name", NAMES)
def test_every_heading_fits_above_the_text(name):
    for title in _strings(GENERATED / f"{name.capitalize()}Text.mc", "headingTitles"):
        assert _width(title, "SMALL") <= WIDTH_OF_THE_HEADER, title


def test_every_menu_row_and_subtitle_fits():
    for key, text in siddur_build.build_app_texts.UI_LABELS.items():
        encoded = siddur_build.hebrew_codec.encode(text)
        if key.startswith("ZMAN_"):
            encoded = "00:00 " + encoded
            assert _width(encoded, "SMALL") <= WIDTHS_OF_THE_SUBTITLES[1], text
        assert _width(encoded, "LARGE") <= WIDTH_OF_A_MENU_ROW, text
    labels = GENERATED / "HebrewLabels.mc"
    widest = [max(_width(text, "SMALL") for text in _strings(labels, f"const {name} =")) for name in ["DAYS", "MONTHS", "YEARS"]]
    assert sum(widest) + 2 * _width(" ", "SMALL") <= WIDTHS_OF_THE_SUBTITLES[0]
