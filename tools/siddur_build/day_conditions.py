import collections

Condition = collections.namedtuple("Condition", "all_mask any_mask none_mask omer_day", defaults=(0,))

ANY_NIGHT_OF_THE_OMER = -1
NIGHTS_OF_THE_OMER = 49

FLAG_NAMES = [
    "MORID_HATAL", "REQUEST_RAIN", "ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT",
    "CHANUKAH", "PURIM", "PUBLIC_FAST", "ASERET_YEMEI_TESHUVA", "NO_TACHANUN", "NINTH_OF_AV",
    "SUNDAY", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY",
    "FAST_GEDALIAH_OR_TEVET", "DAY_AFTER_YOM_KIPPUR", "FAST_ESTHER", "SEVENTEEN_TAMMUZ",
    "MOURNER_HOUSE", "PRAYING_ALONE", "MOTZEI_SHABBAT_YOM_TOV",
    "SUKKOT_DAY_BIT_1", "SUKKOT_DAY_BIT_2", "SUKKOT_DAY_BIT_4", "LEAP_YEAR",
    "ISRAEL_DAY", "ISRAEL_DAY_HALLEL", "YOM_HASHOAH",
]
SUKKOT_DAY_BITS = ["SUKKOT_DAY_BIT_1", "SUKKOT_DAY_BIT_2", "SUKKOT_DAY_BIT_4"]
FIRST_COUNTED_SUKKOT_DAY = 2

TAG_MARKER = "~"
FIRST_TAG_CODE = 33
TAG_BASE = 94
TAG_LENGTH = 3


def bit(name):
    return 1 << FLAG_NAMES.index(name)


def condition(all=(), any=(), none=()):
    return Condition(_mask(all), _mask(any), _mask(none))


def condition_for_omer_night(day):
    if day != ANY_NIGHT_OF_THE_OMER and not 1 <= day <= NIGHTS_OF_THE_OMER:
        raise ValueError("no such night of the omer: " + str(day))
    return Condition(0, 0, 0, day)


def condition_for_sukkot_day(festival_day):
    number = festival_day - FIRST_COUNTED_SUKKOT_DAY
    if not 0 <= number < 6:
        raise ValueError("Sukkot day outside the second to seventh: " + str(festival_day))
    chosen = [name for index, name in enumerate(SUKKOT_DAY_BITS) if number >> index & 1]
    return condition(all=chosen, none=[name for name in SUKKOT_DAY_BITS if name not in chosen])


def both(first, second):
    if first is None or second is None:
        return first if second is None else second
    return Condition(first.all_mask | second.all_mask, _either_one_of(first.any_mask, second.any_mask), first.none_mask | second.none_mask, _same_night(first.omer_day, second.omer_day))


def tag_of(condition_id):
    high, low = divmod(condition_id, TAG_BASE)
    return TAG_MARKER + chr(FIRST_TAG_CODE + high) + chr(FIRST_TAG_CODE + low)


def id_of(tag):
    return (ord(tag[1]) - FIRST_TAG_CODE) * TAG_BASE + ord(tag[2]) - FIRST_TAG_CODE


def _either_one_of(first, second):
    if first and second and first & second != min(first, second, key=_size_of):
        raise ValueError("two conditions that each need one of several flags cannot be merged")
    return first & second if first and second else first | second


def _same_night(first, second):
    if first in (0, second):
        return second
    if second == 0 or second == ANY_NIGHT_OF_THE_OMER:
        return first
    if first == ANY_NIGHT_OF_THE_OMER:
        return second
    raise ValueError("a line cannot belong to two nights of the omer")


def _size_of(mask):
    return bin(mask).count("1")


class ConditionRegistry:
    def __init__(self):
        self._conditions = []

    def tag_for(self, condition):
        if condition not in self._conditions:
            self._conditions.append(condition)
        return tag_of(self._conditions.index(condition))

    def monkey_c_source(self):
        masks = [("ALL", 0), ("ANY", 1), ("NONE", 2), ("OMER_DAY", 3)]
        tables = [f"    const {name} = {[c[index] for c in self._conditions]};" for name, index in masks]
        flags = [f"    const {name} = {bit(name)};" for name in FLAG_NAMES]
        return "\n".join(["module Conditions {"] + tables + ["}", "", "module PrayerFlags {"] + flags + ["}", ""])


def _mask(names):
    return sum(bit(name) for name in names)
