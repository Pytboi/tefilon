import math


def slot_widths(diameter, line_height, top, padding):
    radius = diameter / 2
    tops = range(top, diameter - top - line_height + 1, line_height)
    return [_usable_width(radius, slot_top, slot_top + line_height, padding) for slot_top in tops]


def paginate(paragraphs, widths, measure):
    lines = []
    for paragraph in paragraphs:
        _wrap_onto(lines, paragraph.split(), widths, measure)
    return [lines[start:start + len(widths)] for start in range(0, len(lines), len(widths))]


def text_width(encoded, advances):
    return sum(advances.get(code, 0) for code in encoded)


def _chord(radius, y):
    return 2 * math.sqrt(max(0.0, radius * radius - (y - radius) ** 2))


def _usable_width(radius, slot_top, slot_bottom, padding):
    narrowest = min(_chord(radius, slot_top), _chord(radius, slot_bottom))
    return max(0, math.floor(narrowest) - 2 * padding)


def _wrap_onto(lines, words, widths, measure):
    first_line = len(lines)
    for word in words:
        if len(lines) > first_line and _fits(lines[-1] + " " + word, widths[(len(lines) - 1) % len(widths)], measure):
            lines[-1] += " " + word
        else:
            lines.append(word)


def _fits(candidate, width, measure):
    return measure(candidate) <= width
