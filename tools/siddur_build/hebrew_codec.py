import unicodedata

LETTERS = "אבגדהוזחטיךכלםמןנסעףפץצקרשת"
LETTER_CODES = "ABCDEFGHIJKLMNOPQRSTUVWXYZ@"

MARKS_IN_DRAWING_ORDER = {
    "\u05BC": "l",
    "\u05C1": "m",
    "\u05C2": "n",
    "\u05B0": "a",
    "\u05B1": "b",
    "\u05B2": "c",
    "\u05B3": "d",
    "\u05B4": "e",
    "\u05B5": "f",
    "\u05B6": "g",
    "\u05B7": "h",
    "\u05B8": "i",
    "\u05B9": "j",
    "\u05BB": "k",
}

MARK_ALIASES = {"\u05C7": "\u05B8", "\u05BA": "\u05B9"}

PUNCTUATION = {
    "\u05BE": "-",
    "\u05C3": ":",
    "\u05F3": "'",
    "\u05F4": '"',
    "\u2013": "-",
    "\u2014": "-",
}

KEPT_AS_IS = set(" .,:;-()'\"?!0123456789")

DROPPED = set("\u05BD\u05BF\u05C0\u05C4\u05C5\u05C6\u200D\u200E\u200F\u034F\uFEFF")

CODE_FOR_LETTER = dict(zip(LETTERS, LETTER_CODES))
MARK_CODES = set(MARKS_IN_DRAWING_ORDER.values())
HEBREW_FOR_CODE = {**dict(zip(LETTER_CODES, LETTERS)), **{code: mark for mark, code in MARKS_IN_DRAWING_ORDER.items()}}
MARK_RANK = {code: rank for rank, code in enumerate(MARKS_IN_DRAWING_ORDER.values())}


class UnknownCharacter(ValueError):
    pass


def encode(text):
    codes = [_code_for(character) for character in unicodedata.normalize("NFD", text)]
    return _marks_in_drawing_order("".join(codes))


def hebrew_for(code):
    return HEBREW_FOR_CODE[code]


def is_mark(code):
    return code in MARK_CODES


def without_marks(codes):
    return "".join(code for code in codes if not is_mark(code))


def _is_cantillation(character):
    return "\u0591" <= character <= "\u05AF"


def _code_for(character):
    if character in DROPPED or _is_cantillation(character):
        return ""
    character = MARK_ALIASES.get(character, character)
    for table in (CODE_FOR_LETTER, MARKS_IN_DRAWING_ORDER, PUNCTUATION):
        if character in table:
            return table[character]
    if character in KEPT_AS_IS:
        return character
    raise UnknownCharacter(f"{character!r} (U+{ord(character):04X})")


def _marks_in_drawing_order(codes):
    result = []
    for code in codes:
        result.append(code)
        _sink_mark_into_place(result)
    return "".join(result)


def _sink_mark_into_place(result):
    position = len(result) - 1
    while position > 0 and _should_swap(result[position - 1], result[position]):
        result[position - 1], result[position] = result[position], result[position - 1]
        position -= 1


def _should_swap(before, after):
    return is_mark(before) and is_mark(after) and MARK_RANK[before] > MARK_RANK[after]
