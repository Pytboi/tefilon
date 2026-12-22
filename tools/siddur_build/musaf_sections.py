import siddur_build.shacharit_sections

Part = siddur_build.shacharit_sections.Part

SIDDUR = siddur_build.shacharit_sections.SIDDUR
ROSH_HODESH = siddur_build.shacharit_sections.ROSH_HODESH
FESTIVALS = f"{SIDDUR}, Prayers for Three Festivals, "

PARTS = [
    Part("מוסף לראש חודש", "musaf_rosh_chodesh", ROSH_HODESH + "Mussaf"),
    Part("מוסף לחול המועד", "musaf_chol_hamoed", FESTIVALS + "Mussaf"),
    Part("שיר של יום", "musaf_song_of_the_day", siddur_build.shacharit_sections.WEEKDAY + "Song of the Day"),
    Part("ברכי נפשי", "musaf_barchi_nafshi", ROSH_HODESH + "Barchi Nafshi"),
    Part("קוה", "shacharit_kaveh", siddur_build.shacharit_sections.WEEKDAY + "Kaveh"),
    Part("פטום הקטורת", "musaf_incense_rosh_chodesh", ROSH_HODESH + "Incense Offering"),
    Part("עלינו", "shacharit_alenu", siddur_build.shacharit_sections.WEEKDAY + "Alenu"),
]

AMIDA_FILES = ("musaf_rosh_chodesh", "musaf_chol_hamoed")
AFTERWORD = ("musaf_amida_afterword", "אחרי העמידה", "אחרי חזרת הש''צ אומרים")
NO_MUSAF_TITLE = "אין מוסף היום"
