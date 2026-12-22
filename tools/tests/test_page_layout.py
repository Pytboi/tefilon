import siddur_build.page_layout


def _one_per_code(text):
    return len(text)


def test_round_screen_lines_are_narrow_at_the_edges():
    widths = siddur_build.page_layout.slot_widths(diameter=200, line_height=50, top=0, padding=0)
    assert widths == [0, 173, 173, 0]


def test_padding_is_taken_from_both_sides():
    widths = siddur_build.page_layout.slot_widths(diameter=200, line_height=50, top=0, padding=5)
    assert widths == [0, 163, 163, 0]


def test_words_fill_a_line_until_it_is_full():
    pages = siddur_build.page_layout.paginate(["AA BB CC"], [5, 5], _one_per_code)
    assert pages == [["AA BB", "CC"]]


def test_each_paragraph_starts_on_a_new_line():
    pages = siddur_build.page_layout.paginate(["AA", "BB"], [5, 5], _one_per_code)
    assert pages == [["AA", "BB"]]


def test_text_continues_on_the_next_page():
    pages = siddur_build.page_layout.paginate(["AA BB CC"], [2], _one_per_code)
    assert pages == [["AA"], ["BB"], ["CC"]]


def test_a_word_wider_than_the_line_gets_a_line_of_its_own():
    pages = siddur_build.page_layout.paginate(["A LONGWORD B"], [3, 3, 3], _one_per_code)
    assert pages == [["A", "LONGWORD", "B"]]


def test_width_counts_letters_and_ignores_marks():
    advances = {"Z": 10, "M": 6, "i": 0, "m": 0, " ": 4}
    assert siddur_build.page_layout.text_width("Zmi M", advances) == 20


def test_each_line_uses_the_width_of_its_own_slot():
    pages = siddur_build.page_layout.paginate(["AA BB CC"], [2, 5], _one_per_code)
    assert pages == [["AA", "BB CC"]]


def test_slot_position_carries_across_paragraphs():
    pages = siddur_build.page_layout.paginate(["AA", "BB CC DD"], [2, 5], _one_per_code)
    assert pages == [["AA", "BB CC"], ["DD"]]
