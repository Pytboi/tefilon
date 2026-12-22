import siddur_build.conditional_text
import siddur_build.day_conditions
import siddur_build.omer
import siddur_build.shacharit_conditions
import siddur_build.shacharit_sections

CONDITION = siddur_build.day_conditions.condition
PLAN = siddur_build.conditional_text.Plan
SHACHARIT = siddur_build.shacharit_conditions

MOTZEI = CONDITION(all=["MOTZEI_SHABBAT_YOM_TOV"])
FRIDAY = CONDITION(all=["FRIDAY"])
NOT_FRIDAY = CONDITION(none=["FRIDAY"])
FRIDAY_OR_CHOL_HAMOED = CONDITION(any=["FRIDAY", "CHOL_HAMOED_PESACH", "CHOL_HAMOED_SUKKOT"])
PUBLIC_FAST = CONDITION(all=["PUBLIC_FAST"])
FASTS_WITH_AVINU_MALKEINU = CONDITION(any=["ASERET_YEMEI_TESHUVA", "FAST_GEDALIAH_OR_TEVET", "FAST_ESTHER", "SEVENTEEN_TAMMUZ"])
ADDS_AFTER_AMIDA = CONDITION(any=["ASERET_YEMEI_TESHUVA", "NO_TACHANUN", "FAST_GEDALIAH_OR_TEVET", "FAST_ESTHER", "SEVENTEEN_TAMMUZ"])

AVINU_MALKEINU = ("אבינו מלכנו חטאנו לפניך", "אבינו מלכנו אל תשיבנו ריקם", FASTS_WITH_AVINU_MALKEINU)
PSALM_FOR_DAYS_WITHOUT_TACHANUN = ("יהי שם יהוה מברך", "יהי שם יהוה מברך", SHACHARIT.NO_TACHANUN)
AFTER_AMIDA_RUBRICS = {"בעשרת ימי תשובה אומרים:", "בימים שאין בהם תחנון אומרים"}

SECTION_CONDITIONS = {
    siddur_build.omer.FILE: siddur_build.omer.EVERY_NIGHT,
    "mincha_amida_repetition": SHACHARIT.WITH_CONGREGATION,
    "shacharit_amida_afterword": ADDS_AFTER_AMIDA,
    "mincha_amida_afterword": ADDS_AFTER_AMIDA,
}

PLANS = {
    "arvit_barchu": PLAN(
        dropped=set(),
        inline={},
        ranges=[("בליל ראש חודש יש הנוהגים לומר", "יהוה אלהי גדלת מאד", SHACHARIT.ROSH_CHODESH)],
    ),
    "shacharit_amida_afterword": PLAN(
        dropped=AFTER_AMIDA_RUBRICS | {siddur_build.shacharit_sections.AMIDA_AFTERWORD_FROM},
        inline={},
        ranges=[AVINU_MALKEINU, PSALM_FOR_DAYS_WITHOUT_TACHANUN],
    ),
    "mincha_amida": SHACHARIT.AMIDA_WITH_ANEINU._replace(
        dropped=SHACHARIT.AMIDA.dropped | {"בעשרת ימי תשובה אומרים:"},
        ranges=SHACHARIT.AMIDA_WITH_ANEINU.ranges + [
            ("בתשעה באב אומרים", "מנחם ציון בבנין ירושלים", SHACHARIT.NINTH_OF_AV),
            ("ברכת כהנים", "ואני אברכם", PUBLIC_FAST),
        ],
    ),
    "mincha_amida_afterword": PLAN(dropped=AFTER_AMIDA_RUBRICS, inline={}, ranges=[AVINU_MALKEINU, PSALM_FOR_DAYS_WITHOUT_TACHANUN]),
    "mincha_vidui": PLAN(
        dropped={"בתענית ציבור אומרים"},
        inline={},
        ranges=[
            ("אנא יהוה אלהינו ואלהי אבותינו", "זכררחמיך", SHACHARIT.WITH_TACHANUN),
            ("בערב שבת אין אומרים", "בערב שבת אין אומרים", FRIDAY_OR_CHOL_HAMOED),
            ("למנצח בנגינת", "למנצח בנגינת", NOT_FRIDAY),
            ("בערב שבת אומרים מזמור", "יהוה מלך גאות לבש", FRIDAY),
            ("תפלה לעני כייעטף", "תפלה לעני כייעטף", PUBLIC_FAST),
        ],
    ),
    "arvit_amidah": SHACHARIT.AMIDA._replace(
        dropped=SHACHARIT.AMIDA.dropped | {"במוצאי שבת ויום טוב אומרים", "במוצאי שבת אומרים", "בכל לילות החול מלבד מוצאי שבת מדלגים לקדיש תתקבל"},
        ranges=SHACHARIT.AMIDA.ranges + [("אתה חוננתנו", "אתה חוננתנו", MOTZEI), ("יהי שם יהוה מברך", "שבראנו לכבודו", MOTZEI), ("בתשעה באב יש אומרים", "בתשעה באב יש אומרים", SHACHARIT.NINTH_OF_AV)],
        removed=(("נוסח עננו בג", "נוסח עננו בג"),),
    ),
}
