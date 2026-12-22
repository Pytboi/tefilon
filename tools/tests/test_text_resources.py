import siddur_build.build_app_texts
import json

import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.note_markup
import siddur_build.text_resources


def _one_per_code(text):
    return len(text)


def test_sections_become_lines_with_a_heading_line_each():
    sections = [("A", ["BB CC"]), ("D", ["EE"])]
    lines, headings = siddur_build.text_resources.lay_out(sections, 5, _one_per_code)
    assert lines == ["#A", "BB CC", "#D", "EE"]
    assert headings == [(0, "A"), (2, "D")]


def test_section_without_title_adds_no_heading():
    lines, headings = siddur_build.text_resources.lay_out([(None, ["AA BB"])], 2, _one_per_code)
    assert lines == ["AA", "BB"]
    assert headings == []


def test_lines_are_stored_in_drawing_order():
    assert siddur_build.text_resources.stored_line("ZmiMFjN") == "NFjMZmi"
    assert siddur_build.text_resources.stored_line("#AB CD") == "#DC BA"


def test_lines_are_split_into_fixed_size_chunks():
    chunks = siddur_build.text_resources.chunks(["1", "2", "3", "4", "5"], 2)
    assert chunks == [["1", "2"], ["3", "4"], ["5"]]


def test_chunk_file_holds_one_text_and_the_position_where_each_line_starts():
    text, starts = json.loads(siddur_build.text_resources.packed_chunk_json(["#A", "B\"C", "D"]))
    assert text == "#AB\"CD"
    assert starts == [0, 2, 5, 6]


def test_every_line_of_a_chunk_is_found_between_two_positions():
    lines = ["#A", "B\"C", "", "D"]
    text, starts = json.loads(siddur_build.text_resources.packed_chunk_json(lines))
    assert [text[starts[index]:starts[index + 1]] for index in range(len(lines))] == lines


def test_a_table_is_written_as_plain_json():
    assert json.loads(siddur_build.text_resources.chunk_json([[1, 2], [3]])) == [[1, 2], [3]]


def test_resource_list_names_every_chunk():
    xml = siddur_build.text_resources.resources_xml({"teh": 2})
    assert '<jsonData id="teh_0" filename="text/teh_0.json"/>' in xml
    assert '<jsonData id="teh_1" filename="text/teh_1.json"/>' in xml


def test_resource_list_names_the_conditions_table():
    xml = siddur_build.text_resources.resources_xml({"teh": 1})
    assert '<jsonData id="conditions" filename="text/conditions.json"/>' in xml


def test_monkey_c_table_lists_chunks_lines_and_headings():
    source = siddur_build.text_resources.monkey_c_table("teh", 2, 7, [(0, "A\"B"), (5, "C")])
    assert "Rez.JsonData.teh_0, Rez.JsonData.teh_1" in source
    assert "7" in source
    assert "[0, 5]" in source
    assert '"A\\"B"' in source


def test_monkey_c_table_imports_the_language_types():
    assert siddur_build.text_resources.monkey_c_table("teh", 1, 1, []).startswith("import Toybox.Lang;")


def test_conditional_paragraph_lines_all_carry_its_tag():
    paragraph = siddur_build.conditional_text.ConditionalParagraph("AA BB CC", siddur_build.day_conditions.condition(all=["PURIM"]))
    lines, _ = siddur_build.text_resources.lay_out([(None, [paragraph])], 5, _one_per_code, tag_for=lambda condition: "~7")
    assert lines == ["~7AA BB", "~7CC"]


def test_plain_paragraphs_are_not_tagged_even_when_a_tagger_is_given():
    lines, _ = siddur_build.text_resources.lay_out([(None, ["AA"])], 5, _one_per_code, tag_for=lambda condition: "~7")
    assert lines == ["AA"]


def test_stored_line_keeps_the_tag_in_front_and_reverses_the_text():
    assert siddur_build.text_resources.stored_line("~!7AB CD") == "~!7DC BA"


def _tag_by_all_mask(condition):
    return "~" + str(condition.all_mask)


def test_conditional_section_tags_its_heading_and_every_line_of_its_text():
    only_on_purim = siddur_build.day_conditions.condition(all=["PURIM"])
    sections = [("T", ["AA"], only_on_purim)]
    lines, headings = siddur_build.text_resources.lay_out(sections, 5, _one_per_code, tag_for=_tag_by_all_mask)
    assert lines == ["~64#T", "~64AA"]
    assert headings == [(0, "T")]


def test_a_conditional_paragraph_inside_a_conditional_section_needs_both_conditions():
    section_condition = siddur_build.day_conditions.condition(any=["PURIM", "CHANUKAH"])
    paragraph = siddur_build.conditional_text.ConditionalParagraph("AA", siddur_build.day_conditions.condition(all=["MORID_HATAL"]))
    lines, _ = siddur_build.text_resources.lay_out([("T", [paragraph, "BB"], section_condition)], 5, _one_per_code, tag_for=_tag_by_all_mask)
    assert lines == ["~0#T", "~1AA", "~0BB"]


def test_monkey_c_table_states_how_many_lines_each_chunk_holds():
    source = siddur_build.text_resources.monkey_c_table("zoh", 2, 7, [], 480)
    assert "function chunkSize() as Number { return 480; }" in source


def test_note_lines_carry_a_kind_marker_after_the_condition_tag():
    note = siddur_build.conditional_text.ConditionalParagraph("AA", None, siddur_build.note_markup.NOTE)
    essential = siddur_build.conditional_text.ConditionalParagraph("BB", None, siddur_build.note_markup.ESSENTIAL_NOTE)
    lines, _ = siddur_build.text_resources.lay_out([(None, [note, essential])], 5, _one_per_code, tag_for=_tag_by_all_mask)
    assert lines == ["^AA", "*BB"]


def test_stored_line_keeps_condition_tag_and_kind_marker_in_front():
    assert siddur_build.text_resources.stored_line("~!3^AB CD") == "~!3^DC BA"
    assert siddur_build.text_resources.stored_line("*AB") == "*BA"


def test_a_subheading_is_one_marked_line_that_is_never_wrapped():
    subheading = siddur_build.conditional_text.ConditionalParagraph("AA BB CC", None, siddur_build.note_markup.SUBHEADING)
    lines, headings = siddur_build.text_resources.lay_out([("T", [subheading, "DD"])], 5, _one_per_code)
    assert lines == ["#T", "$AA BB CC", "DD"]
    assert headings == [(0, "T")]


def test_the_subheading_lines_are_listed_with_or_without_a_condition():
    assert siddur_build.text_resources.subheading_lines(["#A", "$B", "x", "~!$$C"]) == [1, 3]


def test_visibility_runs_join_neighbouring_lines_with_the_same_condition():
    lines = ["#A", "~!!B", "~!!C", "~!\"D", "E", "^F", "~!!^G", "*H"]
    starts, ends, codes = siddur_build.text_resources.visibility_runs(lines)
    assert list(zip(starts, ends, codes)) == [(1, 3, 2), (3, 4, 4), (5, 6, 1), (6, 7, 3)]


def test_the_stored_text_has_no_condition_tag_but_keeps_its_kind():
    assert siddur_build.text_resources.stored_text("~!3^AB CD") == "^DC BA"
    assert siddur_build.text_resources.stored_text("~!3$AB CD") == "$DC BA"
    assert siddur_build.text_resources.stored_text("AB") == "BA"


def test_a_stored_subheading_keeps_its_mark_in_front():
    assert siddur_build.text_resources.stored_line("~!3$AB CD") == "~!3$DC BA"


def test_the_app_has_fewer_text_resources_than_the_compiler_allows():
    listed = (siddur_build.build_app_texts.RESOURCES / "text.xml").read_text(encoding="utf-8")
    assert 0 < listed.count("<jsonData ") <= 254
