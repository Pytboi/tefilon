import siddur_build.sefaria_text


class MarkerNotFound(ValueError):
    pass


def text_of(segment):
    return getattr(segment, "text", segment)


def plain(segment):
    return siddur_build.sefaria_text.without_nikud(siddur_build.sefaria_text.clean(text_of(segment)))


def index_containing(segments, marker, start):
    for index in range(start, len(segments)):
        if marker in plain(segments[index]):
            return index
    raise MarkerNotFound(marker)
