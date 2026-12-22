HUNDREDS = ["", "ק", "ר", "ש"]
TAV = "ת"
GERESH = "׳"
GERSHAYIM = '"'
TENS = ["", "י", "כ", "ל", "מ", "נ", "ס", "ע", "פ", "צ"]
UNITS = ["", "א", "ב", "ג", "ד", "ה", "ו", "ז", "ח", "ט"]
SPECIAL_ENDINGS = {15: "טו", 16: "טז"}


def of(number):
    hundreds, rest = divmod(number, 100)
    return _hundreds_letters(hundreds) + _below_hundred(rest)


def with_marks(letters):
    if len(letters) == 1:
        return letters + GERESH
    return letters[:-1] + GERSHAYIM + letters[-1]


def _hundreds_letters(hundreds):
    letters = TAV * (hundreds // 4)
    return letters + HUNDREDS[hundreds % 4]


def _below_hundred(number):
    if number in SPECIAL_ENDINGS:
        return SPECIAL_ENDINGS[number]
    return TENS[number // 10] + UNITS[number % 10]
