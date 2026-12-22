import json

import pytest

import siddur_build.day_conditions


def test_each_flag_has_its_own_bit():
    assert siddur_build.day_conditions.bit("MORID_HATAL") == 1
    assert siddur_build.day_conditions.bit("REQUEST_RAIN") == 2
    assert siddur_build.day_conditions.bit("ROSH_CHODESH") == 4


def test_condition_collects_all_any_and_none_masks():
    condition = siddur_build.day_conditions.condition(all=["MORID_HATAL"], any=["ROSH_CHODESH", "PURIM"], none=["PUBLIC_FAST"])
    assert condition == siddur_build.day_conditions.Condition(1, 4 + 64, 128)


def test_condition_defaults_to_no_requirements():
    assert siddur_build.day_conditions.condition() == siddur_build.day_conditions.Condition(0, 0, 0)


def test_registry_gives_the_same_tag_to_equal_conditions():
    registry = siddur_build.day_conditions.ConditionRegistry()
    summer = siddur_build.day_conditions.condition(all=["MORID_HATAL"])
    winter = siddur_build.day_conditions.condition(none=["MORID_HATAL"])
    first = registry.tag_for(summer)
    assert registry.tag_for(winter) != first
    assert registry.tag_for(summer) == first


def test_tag_is_a_marker_followed_by_two_printable_characters():
    registry = siddur_build.day_conditions.ConditionRegistry()
    tag = registry.tag_for(siddur_build.day_conditions.condition(all=["PURIM"]))
    assert tag == "~!!"
    assert registry.tag_for(siddur_build.day_conditions.condition(all=["CHANUKAH"])) == "~!\""


def test_masks_json_lists_masks_in_tag_order():
    registry = siddur_build.day_conditions.ConditionRegistry()
    registry.tag_for(siddur_build.day_conditions.condition(all=["MORID_HATAL"]))
    registry.tag_for(siddur_build.day_conditions.condition(none=["MORID_HATAL"], any=["PURIM"]))
    assert json.loads(registry.masks_json()) == [[1, 0], [0, 64], [0, 1], [0, 0]]


def test_monkey_c_source_lists_only_the_flag_bits():
    registry = siddur_build.day_conditions.ConditionRegistry()
    registry.tag_for(siddur_build.day_conditions.condition(all=["MORID_HATAL"]))
    source = registry.monkey_c_source()
    assert "const MORID_HATAL = 1;" in source
    assert "const ROSH_CHODESH = 4;" in source
    assert "const ALL" not in source


def test_both_conditions_must_hold_so_masks_are_merged():
    first = siddur_build.day_conditions.condition(all=["PURIM"], none=["PUBLIC_FAST"])
    second = siddur_build.day_conditions.condition(all=["CHANUKAH"], any=["ROSH_CHODESH", "PURIM"])
    merged = siddur_build.day_conditions.both(first, second)
    assert merged == siddur_build.day_conditions.Condition(64 + 32, 4 + 64, 128)


def test_a_missing_condition_leaves_the_other_unchanged():
    only = siddur_build.day_conditions.condition(all=["PURIM"])
    assert siddur_build.day_conditions.both(None, only) == only
    assert siddur_build.day_conditions.both(only, None) == only
    assert siddur_build.day_conditions.both(None, None) is None


def test_two_conditions_that_each_need_one_of_several_flags_cannot_be_merged():
    first = siddur_build.day_conditions.condition(any=["PURIM", "CHANUKAH"])
    second = siddur_build.day_conditions.condition(any=["ROSH_CHODESH", "PUBLIC_FAST"])
    with pytest.raises(ValueError):
        siddur_build.day_conditions.both(first, second)


def test_the_flags_fit_in_a_watch_number():
    assert len(siddur_build.day_conditions.FLAG_NAMES) <= 31


def test_the_second_day_of_sukkot_needs_none_of_the_day_bits():
    condition = siddur_build.day_conditions.condition_for_sukkot_day(2)
    assert condition == siddur_build.day_conditions.condition(none=["SUKKOT_DAY_BIT_1", "SUKKOT_DAY_BIT_2", "SUKKOT_DAY_BIT_4"])


def test_the_seventh_day_of_sukkot_is_five_after_the_second_in_binary():
    condition = siddur_build.day_conditions.condition_for_sukkot_day(7)
    assert condition == siddur_build.day_conditions.condition(all=["SUKKOT_DAY_BIT_1", "SUKKOT_DAY_BIT_4"], none=["SUKKOT_DAY_BIT_2"])


def test_every_sukkot_day_has_a_different_condition():
    conditions = {siddur_build.day_conditions.condition_for_sukkot_day(day) for day in range(2, 8)}
    assert len(conditions) == 6


def test_a_festival_day_outside_the_second_to_seventh_has_no_condition():
    with pytest.raises(ValueError):
        siddur_build.day_conditions.condition_for_sukkot_day(1)


def test_when_one_any_set_is_inside_the_other_the_smaller_set_is_enough():
    wide = siddur_build.day_conditions.condition(any=["PURIM", "CHANUKAH", "ROSH_CHODESH"])
    narrow = siddur_build.day_conditions.condition(any=["PURIM", "CHANUKAH"])
    assert siddur_build.day_conditions.both(wide, narrow) == narrow
    assert siddur_build.day_conditions.both(narrow, wide) == narrow


def test_the_id_of_a_tag_is_the_place_of_its_condition():
    for condition_id in [0, 1, 93, 94, 200]:
        assert siddur_build.day_conditions.id_of(siddur_build.day_conditions.tag_of(condition_id)) == condition_id
