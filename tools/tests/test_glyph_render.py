import siddur_build.build_app_texts
import siddur_build.glyph_render


def _font():
    return siddur_build.glyph_render.load_font(siddur_build.build_app_texts.FONT_PATH, 18)


def test_letter_has_ink_and_moves_the_pen():
    glyph = siddur_build.glyph_render.letter_glyph(_font(), "B")
    assert glyph.bitmap.width > 0 and glyph.bitmap.height > 0
    assert glyph.xadvance > 0


def test_space_moves_the_pen_without_ink():
    glyph = siddur_build.glyph_render.letter_glyph(_font(), " ")
    assert glyph.xadvance > 0
    assert glyph.bitmap.width == 0


def test_mark_does_not_move_the_pen():
    glyph = siddur_build.glyph_render.mark_glyph(_font(), "i")
    assert glyph.xadvance == 0
    assert glyph.bitmap.width > 0


def test_vowel_below_sits_under_the_letter():
    letter = siddur_build.glyph_render.letter_glyph(_font(), "B")
    qamats = siddur_build.glyph_render.mark_glyph(_font(), "i")
    assert qamats.yoffset >= letter.yoffset + letter.bitmap.height - 1


def test_shin_dot_sits_above_the_letter():
    letter = siddur_build.glyph_render.letter_glyph(_font(), "Z")
    shin_dot = siddur_build.glyph_render.mark_glyph(_font(), "m")
    assert shin_dot.yoffset + shin_dot.bitmap.height <= letter.yoffset + 1


def test_every_code_gets_a_glyph():
    glyphs = siddur_build.glyph_render.all_glyphs(_font())
    assert set("ABZ@ilm -:'\"0").issubset(glyphs)


def test_mark_ink_starts_at_its_own_origin():
    assert siddur_build.glyph_render.mark_glyph(_font(), "i").xoffset == 0


def test_the_holam_is_only_a_small_dot():
    font = siddur_build.glyph_render.load_font(siddur_build.build_app_texts.FONT_PATH, 20)
    assert max(siddur_build.glyph_render.mark_glyph(font, "j").bitmap.size) <= 3
