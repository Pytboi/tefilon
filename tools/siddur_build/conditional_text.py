import collections
import re

import siddur_build.note_markup
import siddur_build.sefaria_text
import siddur_build.segment_search

ConditionalParagraph = collections.namedtuple("ConditionalParagraph", "text condition kind", defaults=(siddur_build.note_markup.PRAYER,))
Plan = collections.namedtuple("Plan", "dropped inline ranges removed stripped", defaults=((), ()))

RUBRIC_MARKUP = re.compile(r"<small><small>([^<]*)</small>(.*?)</small>|<small>([^<]*)</small>", re.S)


def split_runs(raw, rubrics):
    runs, state = [], {"buffer": "", "rubric": None, "position": 0}
    for match in RUBRIC_MARKUP.finditer(raw):
        rubric = (match.group(1) if match.group(1) is not None else match.group(3)).strip()
        if rubric in rubrics:
            _consume_rubric(runs, state, raw, match, rubric)
    state["buffer"] += raw[state["position"]:]
    _flush(runs, state["buffer"], state["rubric"])
    return runs


def tag_inline(raw, rubric_conditions):
    runs = split_runs(raw, set(rubric_conditions))
    if all(rubric is None for _, rubric in runs):
        return [raw]
    return [_paragraph(text, rubric_conditions.get(rubric)) for text, rubric in runs]


def drop_rubric_segments(segments, rubrics):
    return [segment for segment in segments if siddur_build.sefaria_text.clean(segment) not in rubrics]


def condition_between(segments, first_marker, last_marker, condition):
    first = siddur_build.segment_search.index_containing(segments, first_marker, 0)
    last = siddur_build.segment_search.index_containing(segments, last_marker, first)
    marked = [_with_condition(segment, condition) for segment in segments[first:last + 1]]
    return segments[:first] + marked + segments[last + 1:]


def remove_between(segments, first_marker, last_marker):
    first = siddur_build.segment_search.index_containing(segments, first_marker, 0)
    last = siddur_build.segment_search.index_containing(segments, last_marker, first)
    return segments[:first] + segments[last + 1:]


def strip_rubric_markup(segment, rubrics):
    names = "|".join(re.escape(rubric) for rubric in rubrics)
    return re.sub(rf"<small>\s*<small>(?:{names})</small>[^<]*</small>", "", segment) if names else segment


def apply_plan(segments, plan):
    stripped = [strip_rubric_markup(segment, plan.stripped) for segment in segments]
    kept = drop_rubric_segments(stripped, plan.dropped)
    for first_marker, last_marker in plan.removed:
        kept = remove_between(kept, first_marker, last_marker)
    tagged = [item for segment in kept for item in tag_inline(segment, plan.inline)]
    for first_marker, last_marker, condition in plan.ranges:
        tagged = condition_between(tagged, first_marker, last_marker, condition)
    return tagged


def _consume_rubric(runs, state, raw, match, rubric):
    state["buffer"] += raw[state["position"]:match.start()]
    _flush(runs, state["buffer"], state["rubric"])
    state["buffer"], state["position"] = "", match.end()
    if match.group(1) is not None:
        _flush(runs, match.group(2), rubric)
        state["rubric"] = None
    else:
        state["rubric"] = rubric


def _flush(runs, text, rubric):
    if text.strip():
        runs.append((text.strip(), rubric))


def _paragraph(text, condition):
    return ConditionalParagraph(text, condition) if condition is not None else text


def _with_condition(segment, condition):
    return ConditionalParagraph(segment, condition) if isinstance(segment, str) else segment
