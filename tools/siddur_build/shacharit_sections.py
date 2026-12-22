import collections

Part = collections.namedtuple("Part", "title file_name ref")

SIDDUR = "Siddur Edot HaMizrach"
PREPARATORY = f"{SIDDUR}, Preparatory Prayers, "
WEEKDAY = f"{SIDDUR}, Weekday Shacharit, "
ROSH_HODESH = f"{SIDDUR}, Rosh Hodesh, "
FAST_TORAH_READING = f"{SIDDUR}, Fast Days and Mourning, Torah Reading for Fast Days"
STATE_OF_ISRAEL = "Siddur Ashkenaz, Shabbat, Shacharit, Communal Prayers, Prayer of the State of Israel"

PARTS = [
    Part("ברכות השחר", "shacharit_morning_blessings", PREPARATORY + "Morning Blessings"),
    Part("ברכות התורה", "shacharit_torah_blessings", PREPARATORY + "Torah Blessings"),
    Part("פתיחת אליהו", "shacharit_petichat_eliyahu", WEEKDAY + "Petichat Eliyahu"),
    Part("סדר עטיפת ציצית", "shacharit_talit", WEEKDAY + "Order of Talit"),
    Part("סדר הנחת תפילין", "shacharit_tefillin", WEEKDAY + "Order of Tefillin"),
    Part("ותתפלל חנה", "shacharit_hannas_prayer", WEEKDAY + "Hanna's Prayer"),
    Part("תפילת שחרית", "shacharit_morning_prayer", WEEKDAY + "Morning Prayer"),
    Part("פטום הקטורת", "shacharit_incense", WEEKDAY + "Incense Offering"),
    Part("הודו", "shacharit_hodu", WEEKDAY + "Hodu"),
    Part("פסוקי דזמרה", "shacharit_pesukei_dezimra", WEEKDAY + "Pesukei D'Zimra"),
    Part("ק\"ש וברכותיה", "shacharit_shema", WEEKDAY + "The Shema"),
    Part("עמידה", "shacharit_amida", WEEKDAY + "Amida"),
    Part("וידוי", "shacharit_vidui", WEEKDAY + "Vidui"),
    Part("הלל", "shacharit_hallel", ROSH_HODESH + "Hallel"),
    Part("קריאת התורה", "shacharit_torah_reading", WEEKDAY + "Torah Reading"),
    Part("קריאת התורה לתענית", "fast_torah_reading", FAST_TORAH_READING),
    Part("תפילה לשלום המדינה", "shacharit_state_of_israel", STATE_OF_ISRAEL),
    Part("יום השואה", "yom_hashoah", None),
    Part("אשרי", "shacharit_ashrei", WEEKDAY + "Ashrei"),
    Part("ובא לציון", "shacharit_uva_letzion", WEEKDAY + "Uva LeSion"),
    Part("בית יעקב", "shacharit_beit_yaakov", WEEKDAY + "Beit Yaakov"),
    Part("שיר של יום", "shacharit_song_of_the_day", WEEKDAY + "Song of the Day"),
    Part("קוה", "shacharit_kaveh", WEEKDAY + "Kaveh"),
    Part("עלינו", "shacharit_alenu", WEEKDAY + "Alenu"),
]

AMIDA_FILE = "shacharit_amida"
AMIDA_REPLACED_FROM = "יהיו לרצון"
AMIDA_REPLACED_THROUGH = "בלבב שלם"

AMIDA_AFTERWORD_FILE = "shacharit_amida_afterword"
AMIDA_AFTERWORD_FROM = "בראש חודש אומרים כאן הלל"
AMIDA_AFTERWORD_TITLE = "אחרי העמידה"

AFTERWORD = (AMIDA_AFTERWORD_FILE, AMIDA_AFTERWORD_TITLE, AMIDA_AFTERWORD_FROM)
