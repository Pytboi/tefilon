import re

import siddur_build.conditional_text
import siddur_build.day_conditions

HEADING_PREFIX = "## "
CONDITION_PREFIX = re.compile(r"^\[([^\]]*)\]\s*(.*)$")


def parse(text):
    order, texts = [], {}
    for line in (line.strip() for line in text.splitlines()):
        if line.startswith(HEADING_PREFIX):
            _start_section(order, texts, line[len(HEADING_PREFIX):].strip())
        elif line:
            _add_line(order, texts, line)
    return order, texts


def condition_from(spec):
    names = {"all": [], "any": [], "none": []}
    for token in spec.split():
        _sort_token(names, token)
    return siddur_build.day_conditions.condition(**names)


def _start_section(order, texts, title):
    name = f"section_{len(order)}"
    order.append((title, name))
    texts[name] = []


def _add_line(order, texts, line):
    if not order:
        raise ValueError("text before the first heading: " + line)
    match = CONDITION_PREFIX.match(line)
    texts[order[-1][1]].append(_paragraph(match) if match else line)


def _paragraph(match):
    return siddur_build.conditional_text.ConditionalParagraph(match.group(2), condition_from(match.group(1)))


def _sort_token(names, token):
    if token.startswith("!"):
        names["none"].append(token[1:])
    elif token.startswith("?"):
        names["any"].extend(token[1:].split("|"))
    else:
        names["all"].append(token)
