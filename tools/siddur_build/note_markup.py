import re

PRAYER = "prayer"
NOTE = "note"
ESSENTIAL_NOTE = "essential"
SUBHEADING = "subheading"

SMALL_TAG = re.compile(r"(</?small>)")
ANY_TAG = re.compile(r"<[^>]+>")
VOWELS = re.compile(r"[\u05B0-\u05C7]")
HEBREW_LETTER = re.compile(r"[א-ת]")
ESSENTIAL_WORDS = ["הקהל", "החזן", 'הש"ץ', "הש״ץ", "שליח ציבור", "עונים", "וחוזרים", "[אמן]"]
NOTE_KINDS = (NOTE, ESSENTIAL_NOTE)


def runs(raw):
    classified = [(text.strip(), _kind_inside(text, inside)) for text, inside in _pieces(raw)]
    return _merged([(text, kind) for text, kind in classified if ANY_TAG.sub("", text).strip()])


def kind_of(text):
    plain = ANY_TAG.sub("", text)
    if VOWELS.search(plain) or not HEBREW_LETTER.search(plain):
        return PRAYER
    return ESSENTIAL_NOTE if any(word in plain for word in ESSENTIAL_WORDS) else NOTE


def _pieces(raw):
    pieces, depth = [], 0
    for token in SMALL_TAG.split(raw):
        if token == "<small>":
            depth += 1
        elif token == "</small>":
            depth -= 1
        else:
            pieces.append((token, depth > 0))
    return pieces


def _kind_inside(text, inside):
    return kind_of(text) if inside else PRAYER


def _merged(items):
    result = []
    for text, kind in items:
        if result and kind in NOTE_KINDS and result[-1][1] in NOTE_KINDS:
            result[-1] = (result[-1][0] + " " + text, _stronger(result[-1][1], kind))
        else:
            result.append((text, kind))
    return result


def _stronger(first, second):
    return ESSENTIAL_NOTE if ESSENTIAL_NOTE in (first, second) else NOTE
