import siddur_build.conditional_text
import siddur_build.day_conditions

CONDITION = siddur_build.day_conditions.condition
PLAN = siddur_build.conditional_text.Plan

DEW_SEASON = CONDITION(all=["MORID_HATAL"])
RAIN_SEASON = CONDITION(none=["MORID_HATAL"])
NO_RAIN_REQUEST = CONDITION(none=["REQUEST_RAIN"])
RAIN_REQUEST = CONDITION(all=["REQUEST_RAIN"])
ASERET = CONDITION(all=["ASERET_YEMEI_TESHUVA"])
ROSH_CHODESH = CONDITION(all=["ROSH_CHODESH"])
PESACH_WEEK = CONDITION(all=["CHOL_HAMOED_PESACH"])
SUKKOT_WEEK = CONDITION(all=["CHOL_HAMOED_SUKKOT"])
CHANUKAH = CONDITION(all=["CHANUKAH"])
PURIM = CONDITION(all=["PURIM"])
ADDS_YAALEH_VEYAVO = CONDITION(any=["ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT"])
ADDS_AL_HANISIM = CONDITION(any=["CHANUKAH", "PURIM"])
WITH_TACHANUN = CONDITION(none=["NO_TACHANUN"])
HALLEL_DAYS = CONDITION(any=["ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT", "CHANUKAH", "ISRAEL_DAY_HALLEL"])
FULL_HALLEL = CONDITION(any=["CHOL_HAMOED_SUKKOT", "CHANUKAH", "ISRAEL_DAY_HALLEL"])
FAST = CONDITION(all=["PUBLIC_FAST"])
LONG_TEXT_FASTS = CONDITION(all=["PUBLIC_FAST"], any=["FAST_GEDALIAH_OR_TEVET", "SEVENTEEN_TAMMUZ"])
SHORT_TEXT_FASTS = CONDITION(all=["PUBLIC_FAST"], none=["FAST_GEDALIAH_OR_TEVET", "SEVENTEEN_TAMMUZ"])
NINTH_OF_AV = CONDITION(all=["PUBLIC_FAST", "NINTH_OF_AV"])
WITH_CONGREGATION = CONDITION(none=["PRAYING_ALONE"])
FAST_WITH_CONGREGATION = CONDITION(all=["PUBLIC_FAST"], none=["PRAYING_ALONE"])
ISRAEL_DAY = CONDITION(all=["ISRAEL_DAY"])
YOM_HASHOAH = CONDITION(all=["YOM_HASHOAH"])
NOT_CHANUKAH = CONDITION(none=["CHANUKAH"])
NOT_CHOL_HAMOED = CONDITION(none=["CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT"])
WITHOUT_MUSAF = CONDITION(none=["ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT"])

AMIDA = PLAN(
    dropped={"בקיץ:", "בחורף:", "בראש חודש ובחול המועד אומרים:", "בחנוכה ופורים אומרים:"},
    inline={
        "בקיץ:": DEW_SEASON,
        "בחורף:": RAIN_SEASON,
        "בעשרת ימי תשובה אומרים:": ASERET,
        "בראש חדש:": ROSH_CHODESH,
        "בחוה\"מ פסח:": PESACH_WEEK,
        "בחוה\"מ סוכות:": SUKKOT_WEEK,
        "בחנוכה אומרים:": CHANUKAH,
        "בפורים אומרים": PURIM,
    },
    ranges=[
        ("ברכנו יהוה אלהינו", "ברכנו יהוה אלהינו", NO_RAIN_REQUEST),
        ("ברך עלינו יהוה אלהינו", "ברך עלינו יהוה אלהינו", RAIN_REQUEST),
        ("יעלה ויבא", "לרחם בו עלינו", ADDS_YAALEH_VEYAVO),
        ("על הנסים ועל הפרקן", "על הנסים ועל הפרקן", ADDS_AL_HANISIM),
    ],
)

ANEINU = [
    ("בתענית ציבור השליח ציבור אומר בחזרה", "העונה לעמו ישראל בעת צרה", FAST),
    ("בתענית אומר היחיד עננו", "בתענית אומר היחיד עננו", SHORT_TEXT_FASTS),
    ("נוסח עננו בג", "נוסח עננו בג", LONG_TEXT_FASTS),
]
AMIDA_WITH_ANEINU = AMIDA._replace(ranges=AMIDA.ranges + ANEINU)

WEEKDAY_PSALMS = [
    ("מזמור ליום ראשון", "לדוד מזמור ליהוה הארץ ומלואה", "SUNDAY"),
    ("מזמור ליום שני", "גדול יהוה ומהלל מאד", "MONDAY"),
    ("מזמור ליום שלישי", "אלהים נצב בעדת", "TUESDAY"),
    ("מזמור ליום רביעי", "אלנקמות יהוה", "WEDNESDAY"),
    ("מזמור ליום חמישי", "הרנינו לאלהים עוזנו", "THURSDAY"),
    ("מזמור ליום ששי", "יהוה מלך גאות לבש", "FRIDAY"),
]
SPECIAL_PSALMS = [
    ("אלדמילך", "אלדמילך", CONDITION(all=["FAST_GEDALIAH_OR_TEVET"])),
    ("רצית יהוה ארצך", "רצית יהוה ארצך", CONDITION(all=["DAY_AFTER_YOM_KIPPUR"])),
    ("שירחנכת הבית", "שירחנכת הבית", CONDITION(all=["CHANUKAH"])),
    ("עלאילת השחר", "עלאילת השחר", CONDITION(any=["FAST_ESTHER", "PURIM"])),
    ("אלהים באו גוים בנחלתך", "אלהים באו גוים בנחלתך", CONDITION(all=["SEVENTEEN_TAMMUZ"])),
    ("שמעוזאת כלהעמים", "ויש שמוסיפים", CONDITION(all=["MOURNER_HOUSE"])),
]
SONG_OF_THE_DAY = PLAN(
    dropped={
        "בכל יום אומר המזמור השיך לאותו יום",
        "בצום גדליה ובעשרה בטבת אומרים",
        "למחרת יום הכיפורים אומרים",
        "בחנוכה אומרים",
        "בתענית אסתר ובפורים אומרים",
        "בשבעה עשר בתמוז אומרים",
        "בבית האבל אומרים",
    },
    inline={},
    ranges=[(header, psalm, CONDITION(all=[day])) for header, psalm, day in WEEKDAY_PSALMS] + SPECIAL_PSALMS,
)

NO_TACHANUN = CONDITION(all=["NO_TACHANUN"])
TORAH_READING_DAYS = CONDITION(any=["MONDAY", "THURSDAY", "ROSH_CHODESH", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT", "CHANUKAH", "PURIM", "PUBLIC_FAST"], none=["PRAYING_ALONE"])
TORAH_READING = PLAN(
    dropped={"לפני הוצאת ספר תורה ביום שיש בו תחנון אומרים:", "ביום שאין בו תחנון אומרים:"},
    inline={},
    ranges=[
        ("אל ארך אפים ורב חסד", "אל ארך אפים ומלא רחמים", WITH_TACHANUN),
        ("יהי יהוה אלהינו עמנו", "יהי יהוה אלהינו עמנו", NO_TACHANUN),
    ],
)

HALLEL_RUBRICS = {
    "בימים שגומרים את ההלל אומר החזן:",
    "בימים שאין גומרים את ההלל מדלגים",
    "בימים שאין גומרים את ההלל אין אומרים",
    "ואומר החזן קדיש תתקבל, ובחנוכה אומר רק חצי קדיש:",
}
HALLEL = PLAN(
    dropped=HALLEL_RUBRICS,
    inline={},
    ranges=[
        ("ברשות מורי ורבותי", "ברשות מורי ורבותי", FULL_HALLEL),
        ("והחזן מברך", "לגמור את ההלל", FULL_HALLEL),
        ("לא לנו יהוה לא לנו", "לא לנו יהוה לא לנו", FULL_HALLEL),
        ("אהבתי כיישמע", "אהבתי כיישמע", FULL_HALLEL),
        ("יהללוך יהוה אלהינו", "יהללוך יהוה אלהינו", FULL_HALLEL),
        ("תתקבל צלותנא", "יפסע שלש פסיעות", NOT_CHANUKAH),
    ],
)

SECTION_CONDITIONS = {
    "shacharit_amida_repetition": WITH_CONGREGATION,
    "shacharit_vidui": WITH_TACHANUN,
    "shacharit_hallel": HALLEL_DAYS,
    "shacharit_torah_reading": TORAH_READING_DAYS,
    "shacharit_state_of_israel": ISRAEL_DAY,
    "fast_torah_reading": FAST_WITH_CONGREGATION,
    "yom_hashoah": YOM_HASHOAH,
    "shacharit_song_of_the_day": NOT_CHOL_HAMOED,
    "shacharit_kaveh": WITHOUT_MUSAF,
    "shacharit_alenu": WITHOUT_MUSAF,
}

PLANS = {
    "shacharit_hallel": HALLEL,
    "shacharit_torah_reading": TORAH_READING,
    "shacharit_song_of_the_day": SONG_OF_THE_DAY,
    "shacharit_amida": AMIDA_WITH_ANEINU,
    "shacharit_vidui": PLAN(dropped=set(), inline={}, ranges=[("בתעניות ציבור אומרים כאן", "בתעניות ציבור אומרים כאן", FAST)]),
    "fast_torah_reading": PLAN(dropped={"קריאת התורה לתענית ציבור"}, inline={}, ranges=[]),
    "shacharit_pesukei_dezimra": PLAN(
        dropped={"בעשרת ימי תשובה מוסיפים"}, inline={}, ranges=[("שיר המעלות ממעמקים", "שיר המעלות ממעמקים", ASERET)]
    ),
    "shacharit_ashrei": PLAN(
        dropped={"ביום שאין אומרים בו תחנון מדלגים למנצח"}, inline={}, ranges=[("למנצח מזמור לדוד יענך", "למנצח מזמור לדוד יענך", WITH_TACHANUN)]
    ),
    "shacharit_beit_yaakov": PLAN(
        dropped={"בימים שאין אומרים תחנון אין אומרים תפלה לדוד"}, inline={}, ranges=[("תפלה לדוד", "תפלה לדוד", WITH_TACHANUN)]
    ),
}
