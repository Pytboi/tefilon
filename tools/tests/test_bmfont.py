import PIL.Image

import siddur_build.bmfont
import siddur_build.glyph_render


def _glyph(width, height, xadvance=0):
    return siddur_build.glyph_render.Glyph(PIL.Image.new("1", (width, height), 1), 0, 0, xadvance)


def test_packed_glyphs_do_not_overlap_and_fit_the_atlas():
    glyphs = {"A": _glyph(10, 12), "B": _glyph(30, 8), "C": _glyph(25, 20), "D": _glyph(5, 5)}
    positions, atlas_width, atlas_height = siddur_build.bmfont.pack(glyphs, max_width=48)
    boxes = [(x, y, x + glyphs[code].bitmap.width, y + glyphs[code].bitmap.height) for code, (x, y) in positions.items()]
    for left in boxes:
        assert left[2] <= atlas_width and left[3] <= atlas_height
        for right in boxes:
            if left is not right:
                assert left[2] <= right[0] or right[2] <= left[0] or left[3] <= right[1] or right[3] <= left[1]


def test_descriptor_lists_every_character_by_code_point():
    glyphs = {"A": _glyph(10, 12, 11), "i": _glyph(6, 3)}
    positions = {"A": (0, 0), "i": (11, 0)}
    text = siddur_build.bmfont.descriptor(glyphs, positions, (32, 16), line_height=26, base=18, page_file="hebrew_0.png")
    assert "chars count=2" in text
    assert "char id=65 x=0 y=0 width=10 height=12 xoffset=0 yoffset=0 xadvance=11 page=0 chnl=15" in text
    assert 'page id=0 file="hebrew_0.png"' in text
    assert "common lineHeight=26 base=18 scaleW=32 scaleH=16 pages=1" in text


def test_zero_width_marks_get_an_advance_covering_their_ink():
    glyphs = {"i": _glyph(6, 3)}
    text = siddur_build.bmfont.descriptor(glyphs, {"i": (0, 0)}, (8, 8), line_height=22, base=16, page_file="p.png")
    assert "xadvance=6 " in text


def test_the_place_of_a_glyph_does_not_depend_on_the_order_they_are_given():
    glyphs = {code: siddur_build.glyph_render.Glyph(PIL.Image.new("1", (3, 4)), 0, 0, 3) for code in "abc"}
    backwards = dict(reversed(glyphs.items()))
    assert siddur_build.bmfont.pack(glyphs, 100) == siddur_build.bmfont.pack(backwards, 100)
