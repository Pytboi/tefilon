import base64
import functools
import json
import pathlib

import PIL.Image
import PIL.ImageDraw

import siddur_build.amida_repetition
import siddur_build.authored_book
import siddur_build.blessings
import siddur_build.bmfont
import siddur_build.conditional_text
import siddur_build.congregation
import siddur_build.day_conditions
import siddur_build.glyph_render
import siddur_build.hebrew_labels
import siddur_build.hebrew_codec
import siddur_build.hebrew_numeral
import siddur_build.note_markup
import siddur_build.omer
import siddur_build.page_layout
import siddur_build.prayer_book
import siddur_build.sefaria_text
import siddur_build.festival_offerings
import siddur_build.musaf_conditions
import siddur_build.musaf_sections
import siddur_build.shacharit_conditions
import siddur_build.shacharit_sections
import siddur_build.weekday_conditions
import siddur_build.weekday_services
import siddur_build.stored_metrics
import siddur_build.subheadings
import siddur_build.yom_hashoah
import siddur_build.source_trims
import siddur_build.wording
import siddur_build.text_resources

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLANS = {**siddur_build.shacharit_conditions.PLANS, **siddur_build.weekday_conditions.PLANS, **siddur_build.musaf_conditions.PLANS}
SECTION_CONDITIONS = {**siddur_build.shacharit_conditions.SECTION_CONDITIONS, **siddur_build.weekday_conditions.SECTION_CONDITIONS}
SOURCES = ROOT / "tools" / "sources"
APP = ROOT / "siddur-app"
RESOURCES = APP / "resources"
GENERATED = APP / "source" / "generated"

SECTION_WITH_NIKUD = "שיר של יום"
NAME_VOWELLED_WITH_VAVS = "יוהוווהו"
DIVINE_NAME = "יהוה"

FONT_PATH = ROOT / "tools" / "fonts" / "DavidLibre-Regular.ttf"
FONT_SIZE = 20
PRAYER_FONT_SIZE = 22
SMALL_FONT_SIZE = 16
LARGE_FONT_SIZE = 24
LARGE_LINE_HEIGHT = 30
SCREEN = 208
LINE_HEIGHT = 22
CONTENT_LINES = 6
TEXT_PADDING = 4
LINES_PER_CHUNK = 180
BIG_BOOK_LINES_PER_CHUNK = 240
FIRST_CODE = 32
LAST_CODE = 126
UI_LABELS = {
    "TEHILLIM": "תהילים",
    "SHACHARIT": "שחרית",
    "MINCHA": "מנחה",
    "MUSAF": "מוסף",
    "ARVIT": "ערבית",
    "BLESSINGS": "ברכות",
    "SHAAT_HADECHAK": "שעת הדחק",
    "HEADINGS": "כותרות",
    "SCROLL_LINES": "גלילה בשורות",
    "SCROLL_PAGES": "גלילה בעמודים",
    "SCROLL_AUTO": "גלילה אוטומטית",
    "AUTO": "אוטומטי",
    "ZMANIM": "זמני היום",
    "PLACE_FOUND": "לפי מיקום השעון",
    "PLACE_SAVED": "לפי מיקום שמור",
    "PLACE_DEFAULT": "לפי ירושלים",
    "PLACE_SEARCHING": "מחפש מיקום...",
    "ZMAN_ALOT": "עלות השחר",
    "ZMAN_NETZ": "הנץ החמה",
    "ZMAN_SHEMA": "סוף זמן ק\"ש",
    "ZMAN_TEFILLA": "סוף זמן תפילה",
    "ZMAN_CHATZOT": "חצות",
    "ZMAN_MINCHA_GEDOLA": "מנחה גדולה",
    "ZMAN_PLAG": "פלג המנחה",
    "ZMAN_SHKIA": "שקיעה",
    "ZMAN_TZEIT": "צאת הכוכבים",
    "SETTINGS": "הגדרות",
    "NOTES_SHOWN": "הערות: מוצגות",
    "NOTES_HIDDEN": "הערות: מוסתרות",
    "SPEED_SLOW": "מהירות: איטית",
    "SPEED_MEDIUM": "מהירות: בינונית",
    "SPEED_FAST": "מהירות: מהירה",
    "PLACE_ISRAEL": "מקום: ארץ ישראל",
    "PLACE_ABROAD": "מקום: חוץ לארץ",
    "JERUSALEM_YES": "ירושלים: כן",
    "JERUSALEM_NO": "ירושלים: לא",
    "MOURNER_YES": "בית אבל: כן",
    "MOURNER_NO": "בית אבל: לא",
    "ISRAEL_HALLEL_YES": "הלל עצמאות: כן",
    "ISRAEL_HALLEL_NO": "הלל עצמאות: לא",
    "PUBLIC_FAST_YES": "תענית ציבור: כן",
    "PUBLIC_FAST_NO": "תענית ציבור: לא",
    "ALONE_YES": "תפילת יחיד: כן",
    "ALONE_NO": "תפילת יחיד: לא",
}


def content_top():
    return (SCREEN - LINE_HEIGHT * CONTENT_LINES) // 2


def text_width():
    narrowest = siddur_build.page_layout.slot_widths(SCREEN, LINE_HEIGHT * CONTENT_LINES, content_top(), TEXT_PADDING)
    return narrowest[0]


def build_font(glyphs, name, line_height):
    positions, width, height = siddur_build.bmfont.pack(glyphs, 256)
    fonts = RESOURCES / "fonts"
    fonts.mkdir(parents=True, exist_ok=True)
    save_image(siddur_build.bmfont.atlas_image(glyphs, positions, (width, height)), fonts / f"{name}_0.png")
    descriptor = siddur_build.bmfont.descriptor(glyphs, positions, (width, height), line_height, line_height - 6, f"{name}_0.png")
    (fonts / f"{name}.fnt").write_text(descriptor, encoding="ascii")


def save_image(image, path):
    # Windows and Linux compress the same picture into different bytes, so a picture that did not change is not written again.
    if path.exists() and _has_same_pixels(image, path):
        return
    image.save(path)


def _has_same_pixels(image, path):
    with PIL.Image.open(path) as stored:
        return stored.mode == image.mode and stored.size == image.size and stored.tobytes() == image.tobytes()


def fonts_xml(names):
    entries = [f'    <font id="{name}" filename="fonts/{name}.fnt" antialias="false"/>' for name in names]
    return "<fonts>\n" + "\n".join(entries) + "\n</fonts>\n"


def metrics_table(glyphs):
    codes = [chr(code) for code in range(FIRST_CODE, LAST_CODE + 1)]
    advance = [glyphs[c].xadvance if c in glyphs else 0 for c in codes]
    ink_left = [glyphs[c].xoffset if c in glyphs else 0 for c in codes]
    ink_width = [glyphs[c].bitmap.width if c in glyphs else 0 for c in codes]
    rows = [base64.b64encode(bytes(row)).decode("ascii") for row in (advance, ink_left, ink_width)]
    return "[" + ", ".join(f'"{row}"' for row in rows) + "]"


def glyph_metrics_source(small, regular, prayer, large):
    return "\n".join([
        "import Toybox.Lang;",
        "import Toybox.StringUtil;",
        "",
        "module GlyphMetrics {",
        f"    const FIRST_CODE = {FIRST_CODE};",
        f"    const REGULAR_ROWS = {metrics_table(regular)};",
        f"    const SMALL_ROWS = {metrics_table(small)};",
        f"    const PRAYER_ROWS = {metrics_table(prayer)};",
        f"    const LARGE_ROWS = {metrics_table(large)};",
        "    function regular() as Array { return decode(REGULAR_ROWS); }",
        "    function small() as Array { return decode(SMALL_ROWS); }",
        "    function prayer() as Array { return decode(PRAYER_ROWS); }",
        "    function large() as Array { return decode(LARGE_ROWS); }",
        "    function decode(rows as Array) as Array {",
        "        var options = {:fromRepresentation => StringUtil.REPRESENTATION_STRING_BASE64, :toRepresentation => StringUtil.REPRESENTATION_BYTE_ARRAY};",
        "        return [StringUtil.convertEncodedString(rows[0], options), StringUtil.convertEncodedString(rows[1], options), StringUtil.convertEncodedString(rows[2], options)];",
        "    }",
        "}",
        "",
    ])


def layout_source():
    return "\n".join([
        "module Layout {",
        f"    const LINE_HEIGHT = {LINE_HEIGHT};",
        f"    const CONTENT_LINES = {CONTENT_LINES};",
        f"    const CONTENT_TOP = {content_top()};",
        f"    const TEXT_WIDTH = {text_width()};",
        f"    const TEXT_RIGHT = {SCREEN // 2 + text_width() // 2};",
        f"    const LINES_PER_CHUNK = {LINES_PER_CHUNK};",
        "}",
        "",
    ])


def ui_text_source():
    entries = [f"    const {name} = {siddur_build.text_resources.monkey_c_string(siddur_build.text_resources.stored_line(_encode(label)))};" for name, label in UI_LABELS.items()]
    return "\n".join(["module UiText {"] + entries + ["}", ""])


def build_launcher_icon(glyphs):
    icon = PIL.Image.new("RGBA", (35, 35), (0, 0, 0, 0))
    PIL.ImageDraw.Draw(icon).ellipse((0, 0, 34, 34), fill=(30, 90, 200, 255))
    letter = glyphs[siddur_build.hebrew_codec.encode("ת")]
    icon.paste((255, 255, 255, 255), ((35 - letter.bitmap.width) // 2, (35 - letter.bitmap.height) // 2), letter.bitmap.convert("L"))
    drawables = RESOURCES / "drawables"
    drawables.mkdir(parents=True, exist_ok=True)
    save_image(icon, drawables / "launcher_icon.png")
    (drawables / "drawables.xml").write_text('<drawables>\n    <bitmap id="LauncherIcon" filename="launcher_icon.png"/>\n</drawables>\n', encoding="utf-8")


@functools.cache
def shacharit_sections():
    parts = siddur_build.shacharit_sections.PARTS
    return service_sections(parts, (siddur_build.shacharit_sections.AMIDA_FILE,), siddur_build.shacharit_sections.AFTERWORD)


@functools.cache
def mincha_sections():
    return service_sections(siddur_build.weekday_services.MINCHA_PARTS, (siddur_build.weekday_services.MINCHA_AMIDA_FILE,), siddur_build.weekday_services.MINCHA_AFTERWORD)


@functools.cache
def arvit_sections():
    return service_sections(siddur_build.weekday_services.ARVIT_PARTS, (siddur_build.weekday_services.ARVIT_AMIDA_FILE,), None, has_repetition=False)


@functools.cache
def musaf_sections():
    parts = siddur_build.musaf_sections.PARTS
    book = service_sections(parts, siddur_build.musaf_sections.AMIDA_FILES, siddur_build.musaf_sections.AFTERWORD, siddur_build.musaf_conditions.SECTION_CONDITIONS)
    return [no_musaf_section()] + book


def no_musaf_section():
    return (_encode(siddur_build.musaf_sections.NO_MUSAF_TITLE), [], siddur_build.musaf_conditions.NO_MUSAF_DAY)


def service_sections(parts, amida_files, afterword, section_conditions=SECTION_CONDITIONS, has_repetition=True):
    texts = {part.file_name: siddur_build.source_trims.trimmed(part.file_name, source_segments(part.file_name)) for part in parts}
    for amida_file in amida_files:
        texts[amida_file] = own_amida_ending(siddur_build.wording.adjusted(amida_file, texts[amida_file]))
    if afterword:
        texts[amida_files[0]], texts[afterword[0]] = siddur_build.prayer_book.split_before(texts[amida_files[0]], afterword[2])
    planned = with_festival_offerings(with_conditions(texts))
    repeated = amida_files if has_repetition else ()
    divided = with_subheadings(with_repetitions(with_congregation(planned), repeated))
    return without_nikud(siddur_build.prayer_book.build_sections(ordered_parts(parts, amida_files, repeated, afterword, section_conditions), divided))


def without_nikud(sections):
    return [(_letters(title), _paragraphs_without_nikud(title, paragraphs), *condition) for title, paragraphs, *condition in sections]


def _paragraphs_without_nikud(title, paragraphs):
    kept = _psalm_count(paragraphs) if title == _encode(SECTION_WITH_NIKUD) else 0
    return paragraphs[:kept] + [_paragraph_without_nikud(paragraph) for paragraph in paragraphs[kept:]]


def _psalm_count(paragraphs):
    kinds = [getattr(paragraph, "kind", None) for paragraph in paragraphs]
    return kinds.index(siddur_build.note_markup.SUBHEADING)


def _paragraph_without_nikud(paragraph):
    return _letters(paragraph) if isinstance(paragraph, str) else paragraph._replace(text=_letters(paragraph.text))


def _letters(encoded):
    return siddur_build.hebrew_codec.without_marks(encoded).replace(_encode(NAME_VOWELLED_WITH_VAVS), _encode(DIVINE_NAME))


def with_congregation(texts):
    return {name: siddur_build.congregation.marked(name, segments) for name, segments in texts.items()}


def with_repetitions(texts, amida_files):
    divided = dict(texts)
    for name in amida_files:
        divided[name], divided[siddur_build.amida_repetition.file_name(name)] = siddur_build.amida_repetition.split(texts[name])
    return divided


def with_subheadings(texts):
    return {name: siddur_build.subheadings.added(name, segments) for name, segments in texts.items()}


def source_segments(file_name):
    if file_name == siddur_build.yom_hashoah.FILE:
        memorial = siddur_build.prayer_book.lines_of((SOURCES / "el_maleh_shoah.txt").read_text(encoding="utf-8"))
        return siddur_build.yom_hashoah.segments(_source_text("tehillim"), memorial)
    if file_name == siddur_build.omer.FILE:
        return siddur_build.omer.segments(_verses(file_name))
    return _verses(file_name)


def with_festival_offerings(texts):
    if siddur_build.festival_offerings.AMIDA_FILE not in texts:
        return texts
    additions = [siddur_build.festival_offerings.pesach_paragraph(_verses(siddur_build.festival_offerings.PESACH_FILE))]
    additions += siddur_build.festival_offerings.sukkot_paragraphs(_verses(siddur_build.festival_offerings.SUKKOT_FILE))
    amida = siddur_build.prayer_book.insert_after(texts[siddur_build.festival_offerings.AMIDA_FILE], siddur_build.festival_offerings.AFTER_MARKER, additions)
    return {**texts, siddur_build.festival_offerings.AMIDA_FILE: amida}


def ordered_parts(parts, amida_files, repeated, afterword, section_conditions):
    order = []
    for part in parts:
        order.append(_entry(part.title, part.file_name, section_conditions))
        if part.file_name in repeated:
            order.append(_entry(siddur_build.amida_repetition.TITLE, siddur_build.amida_repetition.file_name(part.file_name), section_conditions))
        if afterword and part.file_name == amida_files[-1]:
            order.append(_entry(afterword[1], afterword[0], section_conditions))
    return order


def _entry(title, file_name, section_conditions):
    condition = section_conditions.get(file_name)
    return (title, file_name) if condition is None else (title, file_name, condition)


def with_conditions(texts):
    return {name: _planned(name, segments) for name, segments in texts.items()}


def _planned(name, segments):
    plan = PLANS.get(name)
    return siddur_build.conditional_text.apply_plan(segments, plan) if plan else segments


def own_amida_ending(segments):
    own_text = (SOURCES / "elokai_netzor.txt").read_text(encoding="utf-8")
    return siddur_build.prayer_book.replace_between(
        segments,
        siddur_build.shacharit_sections.AMIDA_REPLACED_FROM,
        siddur_build.shacharit_sections.AMIDA_REPLACED_THROUGH,
        siddur_build.prayer_book.lines_of(own_text),
    )


@functools.cache
def shaat_hadechak_sections():
    order, texts = siddur_build.authored_book.parse((SOURCES / "shaat_hadechak.txt").read_text(encoding="utf-8"))
    return without_nikud(siddur_build.prayer_book.build_sections(order, texts))


@functools.cache
def blessings_sections():
    texts = {blessing.file_name: siddur_build.blessings.segments(blessing.file_name, _verses(blessing.file_name)) for blessing in siddur_build.blessings.BOOK}
    order = [(blessing.title, blessing.file_name) for blessing in siddur_build.blessings.BOOK]
    return without_nikud(siddur_build.prayer_book.build_sections(order, with_subheadings(texts)))


@functools.cache
def tehillim_sections():
    chapters = _source_text("tehillim")
    return [(_encode("פרק " + siddur_build.hebrew_numeral.of(number)), [_encode(siddur_build.sefaria_text.clean(verse)) for verse in verses])
            for number, verses in enumerate(chapters, start=1)]


def zohar_sections():
    segments = siddur_build.sefaria_text.flatten(_source_text("zohar_pinchas"))
    return [(None, [_encode(siddur_build.sefaria_text.without_nikud(siddur_build.sefaria_text.clean(segment))) for segment in segments])]


def emit_text(name, sections, measure, registry, lines_per_chunk=LINES_PER_CHUNK):
    lines, headings = siddur_build.text_resources.lay_out(sections, text_width(), measure, registry.tag_for)
    stored = [siddur_build.text_resources.stored_text(line) for line in lines]
    parts = siddur_build.text_resources.chunks(stored, lines_per_chunk)
    _remove_chunks_from(name, len(parts))
    for index, part in enumerate(parts):
        (RESOURCES / "text" / f"{name}_{index}.json").write_text(siddur_build.text_resources.packed_chunk_json(part), encoding="ascii")
    _write_table(name, siddur_build.text_resources.SUBHEADINGS_PART, siddur_build.text_resources.subheading_lines(lines))
    _write_table(name, siddur_build.text_resources.VISIBILITY_PART, siddur_build.text_resources.visibility_runs(lines))
    visual_headings = [(line, siddur_build.text_resources.stored_line(title)) for line, title in headings]
    table = siddur_build.text_resources.monkey_c_table(name, len(parts), len(lines), visual_headings, lines_per_chunk)
    (GENERATED / f"{name.capitalize()}Text.mc").write_text(table, encoding="utf-8")
    return len(parts)


def _remove_chunks_from(name, first_unused):
    for path in (RESOURCES / "text").glob(f"{name}_*.json"):
        number = path.stem.removeprefix(f"{name}_")
        if number.isdigit() and int(number) >= first_unused:
            path.unlink()


def _write_table(name, part, table):
    (RESOURCES / "text" / f"{name}_{part}.json").write_text(siddur_build.text_resources.chunk_json(table), encoding="ascii")


def build_glyph_files():
    glyphs = siddur_build.glyph_render.all_glyphs(siddur_build.glyph_render.load_font(FONT_PATH, FONT_SIZE))
    prayer = siddur_build.glyph_render.all_glyphs(siddur_build.glyph_render.load_font(FONT_PATH, PRAYER_FONT_SIZE))
    large = siddur_build.glyph_render.all_glyphs(siddur_build.glyph_render.load_font(FONT_PATH, LARGE_FONT_SIZE))
    small = siddur_build.glyph_render.all_glyphs(siddur_build.glyph_render.load_font(FONT_PATH, SMALL_FONT_SIZE))
    build_font(small, "hebrew_small", LINE_HEIGHT)
    build_font(glyphs, "hebrew", LINE_HEIGHT)
    build_font(prayer, "hebrew_prayer", LINE_HEIGHT)
    build_font(large, "hebrew_large", LARGE_LINE_HEIGHT)
    (RESOURCES / "fonts.xml").write_text(fonts_xml(["hebrew_small", "hebrew", "hebrew_prayer", "hebrew_large"]), encoding="utf-8")
    (GENERATED / "GlyphMetrics.mc").write_text(glyph_metrics_source(small, glyphs, prayer, large), encoding="utf-8")
    build_launcher_icon(glyphs)


def main():
    for folder in (RESOURCES / "text", GENERATED):
        folder.mkdir(parents=True, exist_ok=True)
    build_glyph_files()
    regular, prayer = _measure("REGULAR"), _measure("PRAYER")
    (GENERATED / "Layout.mc").write_text(layout_source(), encoding="utf-8")
    (GENERATED / "UiText.mc").write_text(ui_text_source(), encoding="utf-8")
    (GENERATED / "HebrewLabels.mc").write_text(siddur_build.hebrew_labels.monkey_c_source(), encoding="utf-8")
    registry = siddur_build.day_conditions.ConditionRegistry()
    counts = {
        "teh": emit_text("teh", tehillim_sections(), regular, registry),
        "shac": emit_text("shac", shacharit_sections(), prayer, registry),
        "mus": emit_text("mus", musaf_sections(), prayer, registry),
        "minch": emit_text("minch", mincha_sections(), prayer, registry),
        "arv": emit_text("arv", arvit_sections(), prayer, registry),
        "dech": emit_text("dech", shaat_hadechak_sections(), prayer, registry),
        "brach": emit_text("brach", blessings_sections(), prayer, registry),
        "zoh": emit_text("zoh", zohar_sections(), regular, registry, BIG_BOOK_LINES_PER_CHUNK),
    }
    (GENERATED / "Conditions.mc").write_text(registry.monkey_c_source(), encoding="utf-8")
    (RESOURCES / "text" / "conditions.json").write_text(registry.masks_json(), encoding="ascii")
    (RESOURCES / "text.xml").write_text(siddur_build.text_resources.resources_xml(counts), encoding="utf-8")
    print(counts, "text width", text_width())


def _measure(table):
    advances = siddur_build.stored_metrics.advances((GENERATED / "GlyphMetrics.mc").read_text(encoding="utf-8"), table)
    return lambda text: siddur_build.page_layout.text_width(text, advances)


def _verses(name):
    return list(siddur_build.sefaria_text.flatten(_source_text(name)))


def _source_text(name):
    return json.loads((SOURCES / f"{name}.json").read_text(encoding="utf-8"))["text"]


def _encode(text):
    return siddur_build.hebrew_codec.encode(text)


if __name__ == "__main__":
    main()
