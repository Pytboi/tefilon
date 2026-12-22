import json

import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.note_markup
import siddur_build.page_layout
import siddur_build.visual_order

HEADING_MARK = "#"
KIND_MARKERS = {siddur_build.note_markup.NOTE: "^", siddur_build.note_markup.ESSENTIAL_NOTE: "*"}
DEFAULT_CHUNK_SIZE = 120


def lay_out(sections, width, measure, tag_for=None):
    lines, headings = [], []
    for section in sections:
        title, paragraphs, condition = (*section, None)[:3]
        if title is not None:
            headings.append((len(lines), title))
            lines.append(_tag_for(condition, tag_for) + HEADING_MARK + title)
        lines.extend(_paragraph_lines(paragraphs, width, measure, tag_for, condition))
    return lines, headings


def heading_condition_ids(lines, headings):
    return [_condition_id(lines[line_index]) for line_index, _ in headings]


def stored_line(line):
    tag, text = _split_tag(line)
    if text.startswith(HEADING_MARK):
        return tag + HEADING_MARK + siddur_build.visual_order.to_visual(text[len(HEADING_MARK):])
    return tag + siddur_build.visual_order.to_visual(text)


def chunks(lines, size):
    return [lines[start:start + size] for start in range(0, len(lines), size)]


def chunk_json(lines):
    return json.dumps(lines, ensure_ascii=True, separators=(",", ":"))


def resources_xml(chunk_counts):
    entries = [_json_data_entry(name, index) for name, count in chunk_counts.items() for index in range(count)]
    return "<resources>\n" + "\n".join(entries) + "\n</resources>\n"


def monkey_c_table(name, chunk_count, line_count, headings, condition_ids=None, chunk_size=DEFAULT_CHUNK_SIZE):
    chunk_ids = ", ".join(f"Rez.JsonData.{name}_{index}" for index in range(chunk_count))
    heading_lines = ", ".join(str(line) for line, _ in headings)
    heading_titles = ", ".join(monkey_c_string(title) for _, title in headings)
    return "\n".join([
        "import Toybox.Lang;",
        "",
        f"module {name.capitalize()} {{",
        f"    function chunkIds() as Array {{ return [{chunk_ids}]; }}",
        f"    function lineCount() as Number {{ return {line_count}; }}",
        f"    function chunkSize() as Number {{ return {chunk_size}; }}",
        f"    function headingLines() as Array {{ return [{heading_lines}]; }}",
        f"    function headingTitles() as Array {{ return [{heading_titles}]; }}",
        f"    function headingConditions() as Array {{ return [{_condition_list(condition_ids, headings)}]; }}",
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
    return ord(tag[1]) - siddur_build.day_conditions.FIRST_TAG_CODE if tag.startswith(siddur_build.day_conditions.TAG_MARKER) else -1


def _condition_list(condition_ids, headings):
    return ", ".join(str(condition_id) for condition_id in (condition_ids or [-1] * len(headings)))


def _text_of(paragraph):
    return paragraph.text if isinstance(paragraph, siddur_build.conditional_text.ConditionalParagraph) else paragraph


def _split_tag(line):
    length = 0
    if line.startswith(siddur_build.day_conditions.TAG_MARKER):
        length = 2
    if line[length:length + 1] in KIND_MARKERS.values():
        length += 1
    return line[:length], line[length:]


def _kind_marker(paragraph):
    kind = getattr(paragraph, "kind", siddur_build.note_markup.PRAYER)
    return KIND_MARKERS.get(kind, "")
