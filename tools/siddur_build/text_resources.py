import json

import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.note_markup
import siddur_build.page_layout
import siddur_build.visual_order

HEADING_MARK = "#"
SUBHEADING_MARK = "$"
KIND_MARKERS = {siddur_build.note_markup.NOTE: "^", siddur_build.note_markup.ESSENTIAL_NOTE: "*"}
DEFAULT_CHUNK_SIZE = 120
SUBHEADINGS_PART = "subs"
VISIBILITY_PART = "runs"


def lay_out(sections, width, measure, tag_for=None):
    lines, headings = [], []
    for section in sections:
        title, paragraphs, condition = (*section, None)[:3]
        if title is not None:
            headings.append((len(lines), title))
            lines.append(_tag_for(condition, tag_for) + HEADING_MARK + title)
        lines.extend(_paragraph_lines(paragraphs, width, measure, tag_for, condition))
    return lines, headings


def subheading_lines(lines):
    return [index for index, line in enumerate(lines) if _split_tag(line)[1].startswith(SUBHEADING_MARK)]


def visibility_runs(lines):
    """Runs of lines that are not always shown: first line, line after the last, and a code.

    The code is twice (the condition id + 1), plus one when the line is a note that can be hidden.
    """
    starts, ends, codes = [], [], []
    for index, line in enumerate(lines):
        code = _visibility_code(line)
        if codes and ends[-1] == index and codes[-1] == code:
            ends[-1] = index + 1
        elif code != 0:
            starts.append(index)
            ends.append(index + 1)
            codes.append(code)
    return [starts, ends, codes]


def stored_text(line):
    return stored_line(_without_condition(line))


def stored_line(line):
    tag, text = _split_tag(line)
    if text.startswith((HEADING_MARK, SUBHEADING_MARK)):
        return tag + text[0] + siddur_build.visual_order.to_visual(text[1:])
    return tag + siddur_build.visual_order.to_visual(text)


def chunks(lines, size):
    return [lines[start:start + size] for start in range(0, len(lines), size)]


def chunk_json(table):
    return json.dumps(table, ensure_ascii=True, separators=(",", ":"))


def packed_chunk_json(lines):
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line))
    return chunk_json(["".join(lines), starts])


def resources_xml(chunk_counts):
    entries = [_json_data_entry(name, part) for name, count in chunk_counts.items() for part in [*range(count), SUBHEADINGS_PART, VISIBILITY_PART]]
    entries.append('    <jsonData id="conditions" filename="text/conditions.json"/>')
    return "<resources>\n" + "\n".join(entries) + "\n</resources>\n"


def monkey_c_table(name, chunk_count, line_count, headings, chunk_size=DEFAULT_CHUNK_SIZE):
    chunk_ids = ", ".join(f"Rez.JsonData.{name}_{index}" for index in range(chunk_count))
    heading_lines = ", ".join(str(line) for line, _ in headings)
    heading_titles = ", ".join(monkey_c_string(title) for _, title in headings)
    return "\n".join([
        "import Toybox.Lang;",
        "",
        f"module {name.capitalize()} {{",
        f"    function chunkIds() as Array {{ return [{chunk_ids}]; }}",
        f"    function subheadingsId() {{ return Rez.JsonData.{name}_{SUBHEADINGS_PART}; }}",
        f"    function visibilityId() {{ return Rez.JsonData.{name}_{VISIBILITY_PART}; }}",
        f"    function lineCount() as Number {{ return {line_count}; }}",
        f"    function chunkSize() as Number {{ return {chunk_size}; }}",
        f"    function headingLines() as Array {{ return [{heading_lines}]; }}",
        f"    function headingTitles() as Array {{ return [{heading_titles}]; }}",
        "}",
        "",
    ])


def _json_data_entry(name, index):
    return f'    <jsonData id="{name}_{index}" filename="text/{name}_{index}.json"/>'


def monkey_c_string(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _paragraph_lines(paragraphs, width, measure, tag_for, section_condition):
    lines = []
    for paragraph in paragraphs:
        tag = _tag_for(_effective_condition(paragraph, section_condition), tag_for) + _kind_marker(paragraph)
        if _is_subheading(paragraph):
            lines.append(tag + SUBHEADING_MARK + paragraph.text)
            continue
        wrapped = siddur_build.page_layout.paginate([_text_of(paragraph)], [width], measure)
        lines.extend(tag + line for page in wrapped for line in page)
    return lines


def _effective_condition(paragraph, section_condition):
    own = paragraph.condition if isinstance(paragraph, siddur_build.conditional_text.ConditionalParagraph) else None
    return siddur_build.day_conditions.both(section_condition, own)


def _tag_for(condition, tag_for):
    return tag_for(condition) if condition is not None and tag_for is not None else ""


def _condition_id(line):
    tag, _ = _split_tag(line)
    return siddur_build.day_conditions.id_of(tag) if tag.startswith(siddur_build.day_conditions.TAG_MARKER) else -1


def _visibility_code(line):
    is_hideable = _without_condition(line).startswith(KIND_MARKERS[siddur_build.note_markup.NOTE])
    return 2 * (_condition_id(line) + 1) + int(is_hideable)


def _without_condition(line):
    return line[siddur_build.day_conditions.TAG_LENGTH:] if line.startswith(siddur_build.day_conditions.TAG_MARKER) else line


def _text_of(paragraph):
    return paragraph.text if isinstance(paragraph, siddur_build.conditional_text.ConditionalParagraph) else paragraph


def _split_tag(line):
    length = 0
    if line.startswith(siddur_build.day_conditions.TAG_MARKER):
        length = siddur_build.day_conditions.TAG_LENGTH
    if line[length:length + 1] in KIND_MARKERS.values():
        length += 1
    return line[:length], line[length:]


def _is_subheading(paragraph):
    return getattr(paragraph, "kind", None) == siddur_build.note_markup.SUBHEADING


def _kind_marker(paragraph):
    kind = getattr(paragraph, "kind", siddur_build.note_markup.PRAYER)
    return KIND_MARKERS.get(kind, "")
