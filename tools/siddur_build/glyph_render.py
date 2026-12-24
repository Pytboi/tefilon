import collections

import PIL.Image
import PIL.ImageChops
import PIL.ImageDraw
import PIL.ImageFont

import siddur_build.hebrew_codec

Glyph = collections.namedtuple("Glyph", "bitmap xoffset yoffset xadvance")

CANVAS = (160, 96)
ORIGIN = (48, 24)
REFERENCE_BASE = {"m": "Z", "n": "Z", "j": "B"}
DEFAULT_REFERENCE_BASE = "B"
DOTS_ABOVE_SHIN = "mn"
PLAIN_CODES = " .,:;-()'\"?!0123456789"


def load_font(path, size):
    # The other engine is missing on some computers, and it draws the holam differently.
    return PIL.ImageFont.truetype(path, size, layout_engine=PIL.ImageFont.Layout.BASIC)


def letter_glyph(font, code):
    character = _character_for(code)
    ink = _draw(font, [(ORIGIN[0], character)])
    return _glyph_from_ink(ink, round(font.getlength(character)))


def mark_glyph(font, code):
    base = _character_for(REFERENCE_BASE.get(code, DEFAULT_REFERENCE_BASE))
    with_mark = _draw(font, [(ORIGIN[0], base + _character_for(code))])
    without_mark = _draw(font, [(ORIGIN[0], base)])
    added = _subtract(with_mark, without_mark)
    if code in DOTS_ABOVE_SHIN:
        added = _only_above(added, without_mark.getbbox()[1])
    ink = _glyph_from_ink(added, 0)
    return ink._replace(xoffset=0)


def all_glyphs(font):
    letters = {code: letter_glyph(font, code) for code in siddur_build.hebrew_codec.LETTER_CODES + PLAIN_CODES}
    marks = {code: mark_glyph(font, code) for code in siddur_build.hebrew_codec.MARK_CODES}
    return {**letters, **marks}


def _character_for(code):
    return code if code in PLAIN_CODES else siddur_build.hebrew_codec.hebrew_for(code)


def _draw(font, placements):
    image = PIL.Image.new("1", CANVAS, 0)
    draw = PIL.ImageDraw.Draw(image)
    draw.fontmode = "1"
    for x, text in placements:
        draw.text((x, ORIGIN[1]), text, font=font, fill=1)
    return image


def _subtract(image, removed):
    return PIL.ImageChops.subtract(image.convert("L"), removed.convert("L")).convert("1")


def _only_above(ink, row):
    # The font has its own drawing of a dotted shin, a little different from the plain one.
    kept = PIL.Image.new("1", ink.size, 0)
    kept.paste(ink.crop((0, 0, ink.width, row)), (0, 0))
    return kept


def _glyph_from_ink(ink, xadvance):
    box = ink.getbbox()
    if box is None:
        return Glyph(PIL.Image.new("1", (0, 0)), 0, 0, xadvance)
    return Glyph(ink.crop(box), box[0] - ORIGIN[0], box[1] - ORIGIN[1], xadvance)

