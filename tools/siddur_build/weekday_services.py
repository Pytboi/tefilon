import collections

import siddur_build.omer
import siddur_build.shacharit_sections

Part = siddur_build.shacharit_sections.Part

SIDDUR = siddur_build.shacharit_sections.SIDDUR
MINCHA = f"{SIDDUR}, Weekday Mincha, "
ARVIT = f"{SIDDUR}, Weekday Arvit, "

MINCHA_PARTS = [
    Part("קרבנות", "mincha_offerings", MINCHA + "Offerings"),
    Part("קריאת התורה לתענית", "fast_torah_reading", siddur_build.shacharit_sections.FAST_TORAH_READING),
    Part("עמידה", "mincha_amida", MINCHA + "Amida"),
    Part("וידוי", "mincha_vidui", MINCHA + "Vidui"),
    Part("יום השואה", "yom_hashoah", None),
    Part("עלינו", "mincha_alenu", MINCHA + "Alenu"),
]

ARVIT_PARTS = [
    Part("פתיחת ערבית", "arvit_barchu", ARVIT + "Barchu"),
    Part("ק\"ש וברכותיה", "arvit_shema", ARVIT + "The Shema"),
    Part("עמידה", "arvit_amidah", ARVIT + "Amidah"),
    Part(siddur_build.omer.TITLE, siddur_build.omer.FILE, f"{SIDDUR}, Counting of the Omer"),
    Part("עלינו", "arvit_alenu", ARVIT + "Alenu"),
]

MINCHA_AMIDA_FILE = "mincha_amida"
MINCHA_AFTERWORD = ("mincha_amida_afterword", "אחרי העמידה", "אבינו מלכנו חטאנו לפניך")
ARVIT_AMIDA_FILE = "arvit_amidah"
