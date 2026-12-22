import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.sefaria_text
import siddur_build.segment_search

SUMMER = siddur_build.day_conditions.condition(all=["MORID_HATAL"])
WINTER = siddur_build.day_conditions.condition(none=["MORID_HATAL"])
ASERET = siddur_build.day_conditions.condition(all=["ASERET_YEMEI_TESHUVA"])


def test_following_text_belongs_to_each_single_rubric():
    raw = "<small>בקיץ:</small> מוריד הטל. <small>בחורף:</small> משיב הרוח"
    runs = siddur_build.conditional_text.split_runs(raw, {"בקיץ:", "בחורף:"})
    assert runs == [("מוריד הטל.", "בקיץ:"), ("משיב הרוח", "בחורף:")]


def test_nested_rubric_covers_only_its_own_small_block():
    raw = "<b>ברוך</b> אתה: <small><small>בעשרת ימי תשובה אומרים:</small> זכרנו לחיים.</small> מי כמוך"
    runs = siddur_build.conditional_text.split_runs(raw, {"בעשרת ימי תשובה אומרים:"})
    assert runs == [("<b>ברוך</b> אתה:", None), ("זכרנו לחיים.", "בעשרת ימי תשובה אומרים:"), ("מי כמוך", None)]


def test_small_text_that_is_not_a_listed_rubric_stays_in_the_text():
    raw = "<small>(תהילים כ)</small> אל ארך"
    assert siddur_build.conditional_text.split_runs(raw, {"בקיץ:"}) == [("<small>(תהילים כ)</small> אל ארך", None)]


def test_runs_are_tagged_with_the_condition_of_their_rubric():
    raw = "<small>בקיץ:</small> מוריד הטל. <small>בחורף:</small> משיב הרוח"
    rubrics = {"בקיץ:": SUMMER, "בחורף:": WINTER}
    tagged = siddur_build.conditional_text.tag_inline(raw, rubrics)
    assert tagged == [
        siddur_build.conditional_text.ConditionalParagraph("מוריד הטל.", SUMMER),
        siddur_build.conditional_text.ConditionalParagraph("משיב הרוח", WINTER),
    ]


def test_text_without_rubrics_stays_one_plain_segment():
    assert siddur_build.conditional_text.tag_inline("אל ארך אפים", {"בקיץ:": SUMMER}) == ["אל ארך אפים"]


def test_segment_that_is_only_a_listed_rubric_is_dropped():
    segments = ["<small>בקיץ:</small>", "ברכנו", "<small>בחורף:</small>", "ברך עלינו"]
    kept = siddur_build.conditional_text.drop_rubric_segments(segments, {"בקיץ:", "בחורף:"})
    assert kept == ["ברכנו", "ברך עלינו"]


def test_segments_between_markers_get_the_condition():
    segments = ["אחד", "ברכנו יהוה", "ברך עלינו", "סוף"]
    result = siddur_build.conditional_text.condition_between(segments, "ברכנו", "ברכנו", SUMMER)
    assert result == ["אחד", siddur_build.conditional_text.ConditionalParagraph("ברכנו יהוה", SUMMER), "ברך עלינו", "סוף"]


def test_marker_matching_ignores_nikud():
    segments = ["בָּרְכֵנוּ יְהֹוָה"]
    result = siddur_build.conditional_text.condition_between(segments, "ברכנו", "ברכנו", SUMMER)
    assert result == [siddur_build.conditional_text.ConditionalParagraph("בָּרְכֵנוּ יְהֹוָה", SUMMER)]


def test_segments_between_markers_are_removed_with_the_markers_included():
    segments = ["אחד", "בשבועות חג", "עוד", "סוף"]
    result = siddur_build.conditional_text.remove_between(segments, "בשבועות", "עוד")
    assert result == ["אחד", "סוף"]


def test_a_nested_rubric_and_its_text_can_be_cut_out_of_a_segment():
    raw = "את יום <small><small>ביו\"ט מוסיף</small> טוב</small> מקרא קדש"
    result = siddur_build.conditional_text.strip_rubric_markup(raw, {"ביו\"ט מוסיף"})
    assert siddur_build.sefaria_text.clean(result) == "את יום מקרא קדש"


def test_a_rubric_after_a_space_inside_the_outer_small_is_cut_out_too():
    raw = "ותתן לנו <small> <small>בשבת</small> (שבתות למנוחה ו)</small>מועדים"
    result = siddur_build.conditional_text.strip_rubric_markup(raw, {"בשבת"})
    assert siddur_build.sefaria_text.clean(result) == "ותתן לנו מועדים"


def test_markup_of_other_rubrics_is_left_alone():
    raw = "<small><small>בקיץ:</small> מוריד הטל</small>"
    assert siddur_build.conditional_text.strip_rubric_markup(raw, {"בשבת"}) == raw


def test_a_plan_removes_strips_and_then_tags_in_one_pass():
    plan = siddur_build.conditional_text.Plan(
        dropped=set(),
        inline={"בקיץ:": SUMMER},
        ranges=[],
        removed=[("בשבועות", "בשבועות")],
        stripped={"בשבת"},
    )
    segments = ["בשבועות חג", "<small>בקיץ:</small> טל <small><small>בשבת</small> שבת</small>"]
    result = siddur_build.conditional_text.apply_plan(segments, plan)
    assert [siddur_build.sefaria_text.clean(siddur_build.segment_search.text_of(item)) for item in result] == ["טל"]
    assert result[0].condition == SUMMER
