import unicodedata

METEG = "\u05BD"

WEEKDAY_AMIDAS = ("shacharit_amida", "mincha_amida", "arvit_amidah")
MUSAF_AMIDAS = ("musaf_rosh_chodesh", "musaf_chol_hamoed")

GRACE_AND_CHARITY = ("חֵן וָחֶסֶד וְרַחֲמִים", "חֵן וָחֶסֶד צְדָקָה וְרַחֲמִים")
WEEKDAY_WORDING = (
    ("אוֹיְבֶיךָ", "אוֹיְבֶךָ"),
    ("וּמַכְנִיעַ מִינִים", "וּמַכְנִיעַ זֵדִים"),
    ("בֵּית יִשְׂרָאֵל, וְעַל פְּלֵיטַת", "בֵּית יִשְׂרָאֵל, וְעַל זִקְנֵיהֶם, וְעַל פְּלֵיטַת"),
    ("קִוִּינוּ כָּל־הַיּוֹם", "קִוִּינוּ וְצִפִּינוּ כָּל־הַיּוֹם"),
    ("אָב הָרַחֲמָן, רַחֵם עָלֵינוּ", "אָב הָרַחֲמָן, חוּס רַחֵם עָלֵינוּ"),
    GRACE_AND_CHARITY,
)
WORDING = {
    **{name: WEEKDAY_WORDING for name in WEEKDAY_AMIDAS},
    **{name: (GRACE_AND_CHARITY,) for name in MUSAF_AMIDAS},
}


class WordingNotFound(ValueError):
    pass


def adjusted(name, segments, wording=WORDING):
    if name not in wording:
        return segments
    segments = [_comparable(segment) for segment in segments]
    for printed, said in wording[name]:
        segments = _replaced_once(segments, _comparable(printed), said)
    return segments


def _comparable(text):
    return unicodedata.normalize("NFD", text).replace(METEG, "")


def _replaced_once(segments, printed, said):
    found = sum(segment.count(printed) for segment in segments)
    if found != 1:
        raise WordingNotFound(f"{printed} appears {found} times")
    return [segment.replace(printed, said) for segment in segments]
