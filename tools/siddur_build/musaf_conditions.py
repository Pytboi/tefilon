import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.festival_offerings
import siddur_build.shacharit_conditions

CONDITION = siddur_build.day_conditions.condition
PLAN = siddur_build.conditional_text.Plan
SHACHARIT = siddur_build.shacharit_conditions

MUSAF_DAYS = CONDITION(any=["ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT"])
NO_MUSAF_DAY = CONDITION(none=["ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT"])
CHOL_HAMOED = CONDITION(any=["CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT"])
ROSH_CHODESH = SHACHARIT.ROSH_CHODESH
LEAP_YEAR = CONDITION(all=["LEAP_YEAR"])
SEASON_INLINE = {"בקיץ:": SHACHARIT.DEW_SEASON, "בחורף:": SHACHARIT.RAIN_SEASON}

ROSH_CHODESH_MUSAF = PLAN(
    dropped={"תפילת מוסף לשבת ראש חודש מובה במוסף של שבת", "מוסף של ראש חודש", "בחנוכה אומרים", "בקיץ:", "בחורף:"},
    inline={**SEASON_INLINE, "בשנה מעוברת אומרים:": LEAP_YEAR},
    ranges=[("על הנסים ועל הפרקן", "ונודה לשמך הגדול סלה", SHACHARIT.CHANUKAH)],
)

FESTIVAL_MUSAF = PLAN(
    dropped={"מוסף לשלש רגלים", "בחזרת הש\"ץ במוסף של חול המועד אומרים", "בשבת אומרים", "בקיץ:", "בחורף:"},
    inline={**SEASON_INLINE, "בפסח:": SHACHARIT.PESACH_WEEK, "בסוכות:": SHACHARIT.SUKKOT_WEEK},
    ranges=[],
    removed=[
        ("בחזרת הש\"ץ במוסף של יו\"ט או שבת אומרים", "ובדברי קדשך כתוב לאמר"),
        ("זמן מתן תורתינו", "זמן מתן תורתינו"),
        ("שמיני חג עצרת הזה", "שמיני חג עצרת הזה"),
        ("חג השבועות", "חג השבועות"),
        ("שמיני חג עצרת", "שמיני חג עצרת"),
        ("רצה נא במנוחתנו", "רצה נא במנוחתנו"),
    ],
    stripped={"בשבת", "ביו\"ט מוסיף"},
)

AFTER_AMIDA = PLAN(
    dropped={"אחרי חזרת הש''צ אומרים", "ואומר החזן קדיש תתקבל"},
    inline={},
    ranges=[("יהא שלמא רבא", "יפסע שלש פסיעות", ROSH_CHODESH)],
)

SPECIAL_PSALMS_NOT_ON_CHOL_HAMOED = SHACHARIT.SPECIAL_PSALMS[:-1]
MOURNERS_PSALM = SHACHARIT.SPECIAL_PSALMS[-1:]
SONG_OF_THE_DAY = SHACHARIT.SONG_OF_THE_DAY._replace(
    ranges=SHACHARIT.SONG_OF_THE_DAY.ranges[:len(SHACHARIT.WEEKDAY_PSALMS)] + MOURNERS_PSALM,
    removed=[(first, last) for first, last, _ in SPECIAL_PSALMS_NOT_ON_CHOL_HAMOED],
)

SECTION_CONDITIONS = {
    "musaf_rosh_chodesh_repetition": siddur_build.day_conditions.both(ROSH_CHODESH, SHACHARIT.WITH_CONGREGATION),
    "musaf_chol_hamoed_repetition": siddur_build.day_conditions.both(CHOL_HAMOED, SHACHARIT.WITH_CONGREGATION),
    "musaf_rosh_chodesh": ROSH_CHODESH,
    "musaf_chol_hamoed": CHOL_HAMOED,
    "musaf_amida_afterword": MUSAF_DAYS,
    "musaf_song_of_the_day": CHOL_HAMOED,
    "musaf_barchi_nafshi": ROSH_CHODESH,
    "shacharit_kaveh": MUSAF_DAYS,
    "musaf_incense_rosh_chodesh": ROSH_CHODESH,
    "shacharit_alenu": MUSAF_DAYS,
}

PLANS = {
    "musaf_rosh_chodesh": ROSH_CHODESH_MUSAF,
    "musaf_chol_hamoed": FESTIVAL_MUSAF,
    "musaf_amida_afterword": AFTER_AMIDA,
    "musaf_song_of_the_day": SONG_OF_THE_DAY,
}
