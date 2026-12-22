import siddur_build.build_app_texts
import siddur_build.day_conditions
import siddur_build.hebrew_codec


def _encoded(text):
    return siddur_build.hebrew_codec.encode(text)


def _shown(title, *flag_names):
    flags = sum(siddur_build.day_conditions.bit(name) for name in flag_names)
    section = next(section for section in siddur_build.build_app_texts.blessings_sections() if section[0] == _encoded(title))
    return " ".join(getattr(p, "text", p) for p in section[1] if _met(getattr(p, "condition", None), flags))


def _met(condition, flags):
    if condition is None:
        return True
    return flags & condition.all_mask == condition.all_mask and (not condition.any_mask or bool(flags & condition.any_mask)) and not flags & condition.none_mask


def test_the_blessing_after_a_meal_has_its_four_blessings_every_day():
    for flags in [[], ["ROSH_CHODESH"], ["CHOL_HAMOED_PESACH"], ["CHOL_HAMOED_SUKKOT"], ["CHANUKAH"], ["PURIM"]]:
        text = _shown("ברכת המזון", *flags)
        for words in ["הזן את-הכל", "על הארץ ועל המזון", "בונה ירושלים", "הוא ייטיב לנו", "הרחמן הוא ישתבח", "עשה שלום במרומיו"]:
            assert _encoded(words) in text, (flags, words)


def test_the_additions_appear_only_on_their_days():
    additions = {
        "ראש חדש הזה": ["ROSH_CHODESH"], "חג המצות הזה": ["CHOL_HAMOED_PESACH"], "חג הסכות הזה": ["CHOL_HAMOED_SUKKOT"],
        "בימי מתתיה": ["CHANUKAH"], "בימי מרדכי": ["PURIM"], "סכת דוד הנופלת": ["CHOL_HAMOED_SUKKOT"],
    }
    for words, own_day in additions.items():
        for flags in [[], ["ROSH_CHODESH"], ["CHOL_HAMOED_PESACH"], ["CHOL_HAMOED_SUKKOT"], ["CHANUKAH"], ["PURIM"]]:
            assert (_encoded(words) in _shown("ברכת המזון", *flags)) == (flags == own_day), (words, flags)


def test_nothing_that_belongs_only_to_shabbat_or_a_festival_is_left():
    for title in ["ברכת המזון", "מעין שלוש"]:
        for flags in [["ROSH_CHODESH"], ["CHOL_HAMOED_PESACH"], ["CHOL_HAMOED_SUKKOT"]]:
            text = _shown(title, *flags)
            for words in ["רצה והחליצנו", "חג השבועות", "הזכרון הזה", "שמיני חג", "ביום טוב מקרא", "מקדש (", "שבת מלכתא"]:
                assert _encoded(words) not in text, (title, flags, words)


def test_the_travelers_prayer_is_whole():
    text = _shown("תפילת הדרך")
    assert _encoded("שתוליכנו לשלום") in text
    assert _encoded("שומע תפלה") in text
