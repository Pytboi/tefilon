import collections

import siddur_build.congregation
import siddur_build.segment_search

Subheading = collections.namedtuple("Subheading", "title marker follows_text", defaults=(True,))
SUB = Subheading

FIRST_BLESSINGS = [SUB("אבות", "אלהי אברהם"), SUB("גבורות", "אתה גבור לעולם")]
KEDUSHAT_HASHEM = SUB("קדושת השם", "אתה קדוש ושמך קדוש")
REQUESTS = [
    SUB("דעת", "אתה חונן לאדם"),
    SUB("תשובה", "השיבנו אבינו"),
    SUB("סליחה", "סלח לנו אבינו"),
    SUB("גאולה", "ראה נא בענינו"),
]
REFUAH = SUB("רפואה", "רפאנו יהוה ונרפא")
LATER_REQUESTS = [
    SUB("ברכת השנים", "ברכנו יהוה אלהינו", follows_text=False),
    SUB("קיבוץ גלויות", "תקע בשופר"),
    SUB("משפט", "השיבה שופטינו"),
    SUB("ברכת המינים", "למינים ולמלשינים"),
    SUB("צדיקים", "על הצדיקים"),
    SUB("בנין ירושלים", "תשכון בתוך"),
    SUB("מלכות דוד", "את צמח דוד"),
    SUB("שומע תפילה", "שמע קולנו"),
]
AVODAH = SUB("עבודה", "רצה יהוה אלהינו")
YAALEH_VEYAVO = SUB("יעלה ויבוא", "יעלה ויבא")
HODAAH = SUB("הודאה", "יכרע ב\"מודים\"")
AL_HANISIM = SUB("על הניסים", "על הנסים ועל הפרקן")
SHALOM = SUB("שלום", "שים שלום טובה וברכה")
OWN_ENDING = SUB("אלהי נצור", "נצור לשוני")

KEDUSHA = "קדושה"
KEDUSHA_OF_A_WEEKDAY = SUB(KEDUSHA, "בחזרת הש\"ץ אומרים")
KEDUSHA_OF_MUSAF = SUB(KEDUSHA, "כתר יתנו לך")
LEADERS_ANEINU = SUB("עננו", "בתענית ציבור השליח ציבור")
MODIM_OF_THE_CONGREGATION = SUB("מודים דרבנן", "בחזרת הש\"ץ כשהחזן אומר מודים")

WEEKDAY_AMIDA = FIRST_BLESSINGS + [KEDUSHAT_HASHEM] + REQUESTS + [REFUAH] + LATER_REQUESTS + [AVODAH, YAALEH_VEYAVO, HODAAH, AL_HANISIM, SHALOM, OWN_ENDING]


def _weekday_repetition(first_of_priestly_blessing):
    return (
        FIRST_BLESSINGS + [KEDUSHA_OF_A_WEEKDAY, KEDUSHAT_HASHEM] + REQUESTS + [LEADERS_ANEINU, REFUAH] + LATER_REQUESTS
        + [AVODAH, YAALEH_VEYAVO, HODAAH, MODIM_OF_THE_CONGREGATION, AL_HANISIM, SUB("ברכת כהנים", first_of_priestly_blessing), SHALOM]
    )


ROSH_CHODESH_DAY = SUB("קדושת היום", "ראשי חדשים לעמך")
FESTIVAL_DAY = [SUB("קדושת היום", "אתה בחרתנו"), SUB("קרבנות המוסף", "את מוסף"), SUB("והשיאנו", "והשיאנו יהוה")]
KETORET = [SUB("פרשת הקטורת", "שהקטירו אבותינו"), SUB("תנו רבנן", "תנו רבנן")]
SHEMA_PARAGRAPHS = [SUB("שמע ישראל", "קודם שיקרא קריאת שמע"), SUB("והיה אם שמוע", "אםשמע תשמעו"), SUB("פרשת ציצית", "ויאמר יהוה אלמשה")]
VIDUI = [SUB("י\"ג מידות", "אל ארך אפים אתה")]
AL_KEN = SUB("על כן נקוה", "על כן נקוה")

SUBHEADINGS = {
    "blessing_after_meal": [
        SUB("זימון", "אם המסובים שלושה"), SUB("הזן את הכל", "האל הזן אותנו"), SUB("נודה לך", "נודה לך יהוה אלהינו על שהנחלת"),
        SUB("על הניסים", "בחנוכה ופורים אומרים"), SUB("רחם", "רחם יהוה אלהינו עלינו"), SUB("יעלה ויבוא", "בראש חודש ביום טוב"),
        SUB("הטוב והמטיב", "האל אבינו, מלכנו"), SUB("הרחמן", "הוא ישתבח על כסא"), SUB("ברכת האורח", "אורח אומר"),
        SUB("סעודת חתן", "בסעודת חתן"), SUB("סעודת מילה", "בסעודת מילה"), SUB("ימות המשיח", "ויקרבנו לימות המשיח"),
    ],
    "blessing_al_hamihya": [SUB("חתימה", "כי אתה טוב ומטיב")],
    "blessing_traveler": [SUB("פסוקים לשמירה", "ויש מוסיפים פסוקים")],
    "arvit_omer": [SUB("לשם יחוד", "לשם יחוד קדשא"), SUB("ברכה וספירה", "על ספירת העמר"), SUB("למנצח בנגינות", "למנצח"), SUB("אנא בכח", "אנא בכח. גדולת")],
    "shacharit_morning_blessings": [
        SUB("נטילת ידיים", "וצונו על נטילת ידים"),
        SUB("אשר יצר", "אשר יצר את האדם"),
        SUB("אלהי נשמה", "אלהי, נשמה"),
        SUB("הנותן לשכוי", "הנותן לשכוי"),
        SUB("המעביר שינה", "המעביר חבלי שנה"),
        SUB("יהי רצון", "שתצילני היום"),
    ],
    "shacharit_torah_blessings": [SUB("ברכת כהנים", "וידבר יהוה אלמשה")],
    "shacharit_petichat_eliyahu": [SUB("פתח אליהו", "פתח אליהו הנביא"), SUB("אמר רבי שמעון", "אחר פתיחת אליהו")],
    "shacharit_tefillin": [SUB("קדש לי", "אחר שיניח התפילין"), SUB("והיה כי יביאך", "והיה כייבאך")],
    "shacharit_morning_prayer": [
        SUB("פרשת העקידה", "זכרנו בזכרון טוב"),
        SUB("אלו דברים", "אלו דברים"),
        SUB("שמע ישראל", "כשיגיע לקריאת שמע"),
        SUB("פרשת התמיד", "שתרחם עלינו, ותמחול"),
    ],
    "shacharit_incense": KETORET + [SUB("אנא בכח", "אנא בכח"), SUB("איזהו מקומן", "איזהו מקומן"), SUB("רבי ישמעאל", "רבי ישמעאל אומר")],
    "shacharit_hodu": [
        SUB("שירו לה'", "שירו ליהוה כלהארץ"),
        SUB("ארוממך", "ארוממך יהוה"),
        SUB("ה' מלך", "עומדים ואומרים"),
        SUB("הושיענו", "הושיענו יהוה אלהינו"),
        SUB("למנצח בנגינות", "טוב לומר מזמור"),
    ],
    "shacharit_pesukei_dezimra": [
        SUB("ברוך שאמר", "כיון שהתחיל לומר"),
        SUB("מזמור לתודה", "מזמור לתודה"),
        SUB("יהי כבוד", "שמונה עשרה פסוקים"),
        SUB("אשרי", "אשרי יושבי ביתך"),
        SUB("הללויה", "הללי נפשי"),
        SUB("ויברך דוד", "יאמר מעומד"),
        SUB("אז ישיר", "אז ישירמשה"),
        SUB("ישתבח", "ישתבח שמך לעד"),
        SUB("שיר המעלות", "ממעמקים קראתיך"),
    ],
    "shacharit_shema": [
        SUB("יוצר אור", "כשיתחיל יוצר אור"),
        SUB("קדושת יוצר", "קדושת יוצר צריך"),
        SUB("אהבת עולם", "אהבת עולם אהבתנו"),
        *SHEMA_PARAGRAPHS,
        SUB("אמת ויציב", "ויציב, ונכון"),
        SUB("עזרת אבותינו", "עזרת אבותינו"),
    ],
    "shacharit_amida": WEEKDAY_AMIDA,
    "shacharit_amida_repetition": _weekday_repetition("כשעוקר הכהן רגליו"),
    "shacharit_vidui": VIDUI + [
        SUB("נפילת אפיים", "ישב ויאמר"),
        SUB("אבינו מלכנו", "אבינו מלכנו, אבינו אתה"),
        SUB("שני וחמישי", "בימי שני וחמישי מוסיפים"),
        SUB("אנשי אמונה", "אנשי אמונה אבדו"),
        SUB("תמהנו מרעות", "תמהנו מרעות"),
        SUB("אל תעש עמנו כלה", "אל תעש עמנו כלה"),
        SUB("והוא רחום", "והוא רחום"),
        SUB("אנא מלך", "אנא מלך רחום"),
        SUB("אין כמוך", "אין כמוך חנון"),
        SUB("הפותח יד", "הפותח יד"),
    ],
    "shacharit_hallel": [
        SUB("בצאת ישראל", "בצאת ישראל"),
        SUB("לא לנו", "לא לנו יהוה לא לנו"),
        SUB("ה' זכרנו", "יהוה זכרנו"),
        SUB("אהבתי", "אהבתי כיישמע"),
        SUB("הודו לה'", "הודו ליהוה כיטוב"),
        SUB("אנא ה'", "אנא יהוה הושיעה"),
        SUB("יהללוך", "יהללוך יהוה אלהינו"),
        SUB("ואברהם זקן", "יש אומרים פסוק זה"),
    ],
    "shacharit_torah_reading": [
        SUB("הוצאת ספר תורה", "שמוציאים ספר תורה"),
        SUB("וזאת התורה", "כשמגיע לדוכן"),
        SUB("ברכות העולה", "ואומר העולה: השם עמכם"),
    ],
    "shacharit_ashrei": [SUB("למנצח", "מזמור לדוד יענך")],
    "shacharit_uva_letzion": [SUB("החזרת ספר תורה", "ומחזירין את ספר התורה")],
    "shacharit_beit_yaakov": [SUB("תפלה לדוד", "תפלה לדוד"), SUB("בית יעקב", "בית יעקב לכו"), SUB("שיר המעלות", "המעלות לדוד לולי")],
    "shacharit_kaveh": [SUB("אין כאלהינו", "אין כאלהינו"), SUB("פטום הקטורת", "פטום הקטורת"), KETORET[1]],
    "shacharit_alenu": [AL_KEN, SUB("אם שמוע תשמע", "ויאמר אםשמוע"), SUB("לדוד ה' אורי", "אורי וישעי")],
    "mincha_offerings": [
        SUB("למנצח על הגיתית", "למנצח עלהגתית"),
        SUB("פרשת התמיד", "וידבר יהוה אלמשה"),
        *KETORET,
        SUB("אשרי", "אשרי יושבי ביתך"),
    ],
    "mincha_amida": WEEKDAY_AMIDA,
    "mincha_amida_repetition": _weekday_repetition("בתענית ציבור כשמתפללים מנחה קטנה"),
    "mincha_vidui": VIDUI + [
        SUB("נפילת אפיים", "יאמר בישיבה"),
        SUB("אבינו מלכנו", "אבינו מלכנו, אבינו אתה"),
        SUB("למנצח", "למנצח בנגינת"),
        SUB("ה' מלך", "בערב שבת אומרים מזמור"),
        SUB("תפלה לעני", "תפלה לעני"),
    ],
    "mincha_alenu": [AL_KEN],
    "arvit_barchu": [SUB("והוא רחום", "והוא רחום")],
    "arvit_shema": [
        SUB("מעריב ערבים", "אשר בדברו"),
        SUB("אהבת עולם", "אהבת עולם"),
        *SHEMA_PARAGRAPHS,
        SUB("ואמונה", "ואמונה כלזאת"),
        SUB("השכיבנו", "השכיבנו"),
    ],
    "arvit_amidah": WEEKDAY_AMIDA + [
        SUB("יהי שם", "יהי שם יהוה מברך"),
        SUB("ויהי נועם", "לפני \"שובה\""),
        SUB("ואתה קדוש", "ואתה קדוש יושב"),
        SUB("שיר למעלות", "שיר למעלות"),
    ],
    "arvit_alenu": [AL_KEN],
    "musaf_rosh_chodesh": FIRST_BLESSINGS + [KEDUSHAT_HASHEM, ROSH_CHODESH_DAY, AVODAH, HODAAH, AL_HANISIM, SHALOM, OWN_ENDING],
    "musaf_rosh_chodesh_repetition": FIRST_BLESSINGS + [
        KEDUSHA_OF_MUSAF, KEDUSHAT_HASHEM, ROSH_CHODESH_DAY, AVODAH, HODAAH, MODIM_OF_THE_CONGREGATION, AL_HANISIM,
        SUB("ברכת כהנים", "אם יש יותר מכהן אחד"), SHALOM,
    ],
    "musaf_chol_hamoed": FIRST_BLESSINGS + [KEDUSHAT_HASHEM] + FESTIVAL_DAY + [AVODAH, HODAAH, SHALOM, OWN_ENDING],
    "musaf_chol_hamoed_repetition": FIRST_BLESSINGS + [KEDUSHA_OF_MUSAF, KEDUSHAT_HASHEM] + FESTIVAL_DAY + [
        AVODAH, HODAAH, MODIM_OF_THE_CONGREGATION, SUB("ברכת כהנים", "כשעוקר הכהן רגליו"), SHALOM,
    ],
}


def added(name, segments, table=SUBHEADINGS):
    result, position = [], 0
    for entry in table.get(name, []):
        index = siddur_build.segment_search.index_containing(segments, entry.marker, position)
        target = segments[index]
        condition = siddur_build.congregation.condition_of(target) if entry.follows_text else None
        result += segments[position:index] + [siddur_build.congregation.subheading(entry.title, condition)]
        if siddur_build.segment_search.plain(target) != entry.title:
            result.append(target)
        position = index + 1
    return result + segments[position:]
