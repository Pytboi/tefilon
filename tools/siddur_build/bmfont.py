import PIL.Image

SPACING = 1


def pack(glyphs, max_width):
    positions = {}
    x = y = row_height = width = 0
    for code, glyph in sorted(glyphs.items(), key=lambda item: (-item[1].bitmap.height, item[0])):
        if x + glyph.bitmap.width > max_width:
            x, y, row_height = 0, y + row_height + SPACING, 0
        positions[code] = (x, y)
        x += glyph.bitmap.width + SPACING
        row_height = max(row_height, glyph.bitmap.height)
        width = max(width, x)
    return positions, width, y + row_height


def descriptor(glyphs, positions, atlas_size, line_height, base, page_file):
    header = [
        'info face="Hebrew" size=0 bold=0 italic=0 charset="" unicode=0 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=1,1',
        f"common lineHeight={line_height} base={base} scaleW={atlas_size[0]} scaleH={atlas_size[1]} pages=1",
        f'page id=0 file="{page_file}"',
        f"chars count={len(glyphs)}",
    ]
    return "\n".join(header + [_char_line(code, glyphs[code], positions[code]) for code in sorted(glyphs)]) + "\n"


def atlas_image(glyphs, positions, atlas_size):
    atlas = PIL.Image.new("RGBA", atlas_size, (0, 0, 0, 0))
    for code, (x, y) in positions.items():
        bitmap = glyphs[code].bitmap
        if bitmap.width:
            atlas.paste((255, 255, 255, 255), (x, y), bitmap.convert("L"))
    return atlas


def _char_line(code, glyph, position):
    return (
        f"char id={ord(code)} x={position[0]} y={position[1]} width={glyph.bitmap.width} height={glyph.bitmap.height} "
        f"xoffset={glyph.xoffset} yoffset={glyph.yoffset} xadvance={glyph.xadvance or glyph.bitmap.width} page=0 chnl=15"
    )
