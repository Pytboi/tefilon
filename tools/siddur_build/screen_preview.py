import PIL.Image
import PIL.ImageChops
import PIL.ImageDraw

import siddur_build.visual_order

SCREEN = 208
MARK_BESIDE_LEFT = {("F", "l")}
MARK_CENTERED_ON = {("F", "j")}


def render_page(lines, slots, glyphs, scale=3):
    screen = PIL.Image.new("RGB", (SCREEN, SCREEN), (0, 0, 0))
    for (top, width), line in zip(slots, lines):
        _draw_line(screen, siddur_build.visual_order.to_visual(line), top, width, glyphs)
    _mask_round(screen)
    return screen.resize((SCREEN * scale, SCREEN * scale), PIL.Image.NEAREST)


def line_width(visual_line, glyphs):
    return sum(glyphs[code].xadvance for code in visual_line)


def mark_x(base_x, base_code, base, mark_code, mark):
    left = base_x + base.xoffset
    if (base_code, mark_code) in MARK_BESIDE_LEFT:
        return left - mark.bitmap.width - 1
    if mark_code == "m":
        return left + base.bitmap.width - mark.bitmap.width
    if mark_code == "n":
        return left
    if mark_code == "j" and (base_code, mark_code) not in MARK_CENTERED_ON:
        return left - mark.bitmap.width // 2
    return left + (base.bitmap.width - mark.bitmap.width) // 2


def _draw_line(screen, visual_line, top, width, glyphs):
    x = SCREEN // 2 + width // 2 - line_width(visual_line, glyphs)
    for cluster in siddur_build.visual_order.clusters(visual_line):
        x = _draw_cluster(screen, cluster, x, top, glyphs)


def _draw_cluster(screen, cluster, x, top, glyphs):
    base = glyphs[cluster[0]]
    _blit(screen, base, x + base.xoffset, top + base.yoffset)
    for mark_code in cluster[1:]:
        mark = glyphs[mark_code]
        _blit(screen, mark, mark_x(x, cluster[0], base, mark_code, mark), top + mark.yoffset)
    return x + base.xadvance


def _blit(screen, glyph, x, y):
    if glyph.bitmap.width:
        screen.paste((255, 255, 255), (x, y), glyph.bitmap.convert("L"))


def _mask_round(screen):
    mask = PIL.Image.new("L", screen.size, 0)
    PIL.ImageDraw.Draw(mask).ellipse((0, 0, SCREEN - 1, SCREEN - 1), fill=255)
    screen.paste((40, 40, 40), (0, 0), PIL.ImageChops.invert(mask))

