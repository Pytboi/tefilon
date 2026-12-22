import html
import re

TAG = re.compile(r"<[^>]+>")
SECTION_MARKER = re.compile(r"\{[פס]\}")
REFERENCE = re.compile(r"\([^()\u05B0-\u05C7]*\)")
NIKUD_AND_CANTILLATION = re.compile(r"[\u0591-\u05C7]")
QERE_BRACKETS = re.compile(r"[\[\]]")
SPACES = re.compile(r"\s+")


def clean(text):
    text = html.unescape(TAG.sub("", text)).replace("\u05C0", " ").replace("|", " ")
    text = REFERENCE.sub(" ", SECTION_MARKER.sub(" ", text))
    return SPACES.sub(" ", QERE_BRACKETS.sub("", text)).strip()


def flatten(nested):
    if isinstance(nested, str):
        yield nested
        return
    for item in nested:
        yield from flatten(item)


def without_nikud(text):
    return NIKUD_AND_CANTILLATION.sub("", text)
