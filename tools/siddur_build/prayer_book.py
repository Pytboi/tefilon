import siddur_build.conditional_text
import siddur_build.hebrew_codec
import siddur_build.sefaria_text
import siddur_build.segment_search

MarkerNotFound = siddur_build.segment_search.MarkerNotFound


def paragraphs(segments):
    return [paragraph for segment in segments for paragraph in _paragraphs_of(segment)]


def build_sections(order, texts):
    return [_section(entry, texts) for entry in order]


def replace_between(segments, first_marker, last_marker, replacement):
    first = siddur_build.segment_search.index_containing(segments, first_marker, 0)
    last = siddur_build.segment_search.index_containing(segments, last_marker, first)
    return segments[:first] + replacement + segments[last + 1:]


def insert_after(segments, marker, additions):
    index = siddur_build.segment_search.index_containing(segments, marker, 0)
    return segments[:index + 1] + additions + segments[index + 1:]


def split_before(segments, marker):
    index = siddur_build.segment_search.index_containing(segments, marker, 0)
    return segments[:index], segments[index:]


def lines_of(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


def _paragraphs_of(segment):
    condition = getattr(segment, "condition", None)
    if getattr(segment, "kind", None) == siddur_build.note_markup.SUBHEADING:
        return _paragraph(segment.text, segment.kind, condition)
    runs = siddur_build.note_markup.runs(siddur_build.segment_search.text_of(segment))
    return [paragraph for text, kind in runs for paragraph in _paragraph(text, kind, condition)]


def _paragraph(text, kind, condition):
    cleaned = siddur_build.sefaria_text.clean(text)
    if not cleaned:
        return []
    encoded = siddur_build.hebrew_codec.encode(cleaned)
    if condition is None and kind == siddur_build.note_markup.PRAYER:
        return [encoded]
    return [siddur_build.conditional_text.ConditionalParagraph(encoded, condition, kind)]


def _encoded(text, segment):
    encoded = siddur_build.hebrew_codec.encode(text)
    if isinstance(segment, siddur_build.conditional_text.ConditionalParagraph):
        return siddur_build.conditional_text.ConditionalParagraph(encoded, segment.condition)
    return encoded


def _section(entry, texts):
    title, name, *condition = entry
    return (siddur_build.hebrew_codec.encode(title), paragraphs(texts[name]), *condition)
