import base64
import collections
import re

import siddur_build.build_app_texts

Bitmap = collections.namedtuple("Bitmap", "width")
Glyph = collections.namedtuple("Glyph", "xadvance xoffset bitmap")
FIRST = siddur_build.build_app_texts.FIRST_CODE


def _glyphs():
    return {chr(FIRST): Glyph(4, 0, Bitmap(3)), chr(FIRST + 2): Glyph(10, 2, Bitmap(7))}


def _decoded_rows(table_source):
    return [list(base64.b64decode(text)) for text in re.findall(r'"([^"]*)"', table_source)]


def test_the_metrics_of_a_font_are_three_rows_of_bytes_one_per_character_code():
    rows = _decoded_rows(siddur_build.build_app_texts.metrics_table(_glyphs()))
    assert len(rows) == 3
    assert all(len(row) == siddur_build.build_app_texts.LAST_CODE - FIRST + 1 for row in rows)


def test_the_rows_hold_the_advance_the_left_of_the_ink_and_its_width():
    advance, ink_left, ink_width = _decoded_rows(siddur_build.build_app_texts.metrics_table(_glyphs()))
    assert [advance[0], advance[2]] == [4, 10]
    assert [ink_left[0], ink_left[2]] == [0, 2]
    assert [ink_width[0], ink_width[2]] == [3, 7]


def test_a_character_without_a_glyph_has_zeros_in_all_rows():
    rows = _decoded_rows(siddur_build.build_app_texts.metrics_table(_glyphs()))
    assert [row[1] for row in rows] == [0, 0, 0]
