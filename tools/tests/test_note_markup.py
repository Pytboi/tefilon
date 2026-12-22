import siddur_build.note_markup


def test_text_without_small_markup_is_one_prayer_run():
    assert siddur_build.note_markup.runs("בָּרוּךְ אַתָּה") == [("בָּרוּךְ אַתָּה", siddur_build.note_markup.PRAYER)]


def test_unvocalized_small_text_is_a_note_between_prayer_runs():
    raw = "בָּרוּךְ <small>בחזרת הש\"ץ אומרים</small> אַתָּה"
    kinds = [kind for _, kind in siddur_build.note_markup.runs(raw)]
    assert kinds == [siddur_build.note_markup.PRAYER, siddur_build.note_markup.ESSENTIAL_NOTE, siddur_build.note_markup.PRAYER]


def test_vocalized_small_text_is_prayer():
    assert siddur_build.note_markup.runs("<small>אָבִינוּ מַלְכֵּנוּ</small>") == [("אָבִינוּ מַלְכֵּנוּ", siddur_build.note_markup.PRAYER)]


def test_outer_small_wrappers_are_transparent_and_only_the_inner_rubric_is_a_note():
    raw = "<small><small>בעשרת ימי תשובה אומרים:</small> זָכְרֵנוּ לְחַיִּים</small>"
    assert siddur_build.note_markup.runs(raw) == [
        ("בעשרת ימי תשובה אומרים:", siddur_build.note_markup.NOTE),
        ("זָכְרֵנוּ לְחַיִּים", siddur_build.note_markup.PRAYER),
    ]


def test_notes_about_who_says_what_are_essential():
    words = ["ואומר החזן חצי קדיש", "ועונים הקהל:", "בחזרת הש\"ץ אומרים", "אומר השליח ציבור", "וחוזרים:"]
    for text in words:
        assert siddur_build.note_markup.runs(f"<small>{text}</small>")[0][1] == siddur_build.note_markup.ESSENTIAL_NOTE


def test_other_notes_can_be_hidden():
    assert siddur_build.note_markup.runs("<small>יזהר לומר בכוונה</small>")[0][1] == siddur_build.note_markup.NOTE


def test_the_response_amen_in_brackets_is_essential():
    assert siddur_build.note_markup.runs("<small>[אמן]</small>")[0][1] == siddur_build.note_markup.ESSENTIAL_NOTE


def test_empty_runs_are_dropped():
    assert siddur_build.note_markup.runs(" <small> </small> ") == []


def test_text_of_an_outer_small_next_to_an_inner_small_is_classified_by_itself():
    raw = "<small>יזהר לומר בכוונה <small>(בא\"ח ויגש)</small></small>"
    result = siddur_build.note_markup.runs(raw)
    assert [kind for _, kind in result] == [siddur_build.note_markup.NOTE]
    assert "יזהר" in result[0][0] and "ויגש" in result[0][0]
