import siddur_build.build_app_texts
import siddur_build.congregation
import siddur_build.day_conditions
import siddur_build.hebrew_codec
import siddur_build.note_markup
import siddur_build.stored_metrics
import siddur_build.subheadings

SERVICES = {
    "shacharit": siddur_build.build_app_texts.shacharit_sections,
    "mincha": siddur_build.build_app_texts.mincha_sections,
    "arvit": siddur_build.build_app_texts.arvit_sections,
    "musaf": siddur_build.build_app_texts.musaf_sections,
}
WIDEST_SUBHEADING = 170


def _encoded(text):
    return _letters(siddur_build.hebrew_codec.encode(text))


def _letters(encoded):
    return "".join(code for code in encoded if not siddur_build.hebrew_codec.is_mark(code))


def _met(condition, flags):
    if condition is None:
        return True
    return (flags & condition.all_mask) == condition.all_mask and (not condition.any_mask or bool(flags & condition.any_mask)) and not flags & condition.none_mask


def _said(service, *names):
    flags = sum(siddur_build.day_conditions.bit(name) for name in names)
    shown = []
    for title, paragraphs, *condition in SERVICES[service]():
        if _met(condition[0] if condition else None, flags):
            shown.append(("heading", title))
            shown += [(getattr(p, "kind", "prayer"), _letters(getattr(p, "text", p))) for p in paragraphs if _met(getattr(p, "condition", None), flags)]
    return shown


def _contains(shown, words):
    return any(_encoded(words) in text for _, text in shown)


def _titles(shown, kind):
    return [text for shown_kind, text in shown if shown_kind == kind]


def test_someone_praying_alone_sees_nothing_that_needs_a_congregation():
    for service in SERVICES:
        for day in [["MONDAY"], ["TUESDAY"], ["ROSH_CHODESH", "NO_TACHANUN"], ["CHOL_HAMOED_PESACH", "NO_TACHANUN"], ["CHANUKAH", "NO_TACHANUN"], ["SUNDAY", "MOTZEI_SHABBAT_YOM_TOV"]]:
            alone = _said(service, "PRAYING_ALONE", *day)
            for words in ["יתגדל ויתקדש", "יהא שלמא רבא", "תתקבל צלותנא", "ברכו את יהוה", "נקדישך", "כתר יתנו", "ואומר החזן", "וחוזר החזן", "בחזרת הש", "חצי קדיש", "קדיש תתקבל", "קדיש \"", "הקדיש הזה"]:
                assert not _contains(alone, words), (service, day, words)


def test_with_a_congregation_the_same_parts_are_there():
    together = _said("shacharit", "MONDAY")
    for words in ["יתגדל ויתקדש", "נקדישך", "אל ארך אפים אתה"]:
        assert _contains(together, words), words


def test_the_thirteen_attributes_are_left_out_of_the_tachanun_of_an_individual():
    for service in ["shacharit", "mincha"]:
        alone = _said(service, "PRAYING_ALONE", "MONDAY")
        assert _encoded("וידוי") in _titles(alone, "heading")
        assert not _contains(alone, "אל ארך אפים אתה")
        assert _contains(alone, "רחום וחנון")


def test_every_kaddish_is_followed_by_a_heading_or_the_end_so_it_can_be_skipped():
    for service in SERVICES:
        for day in [["MONDAY"], ["ROSH_CHODESH", "NO_TACHANUN"], ["SUNDAY", "MOTZEI_SHABBAT_YOM_TOV"]]:
            shown = _said(service, *day)
            for index, (kind, text) in enumerate(shown):
                if kind == siddur_build.note_markup.SUBHEADING and _encoded("קדיש") in text:
                    following = [entry for entry in shown[index + 1:] if entry[0] in ("heading", siddur_build.note_markup.SUBHEADING)]
                    end = shown.index(following[0], index + 1) if following else len(shown)
                    assert end - index < 40, (service, day)
                    assert _encoded("יתגדל") in " ".join(text for _, text in shown[index:end])


def test_the_repetition_is_a_main_heading_after_the_silent_amida():
    for service in ["shacharit", "mincha"]:
        titles = _titles(_said(service, "TUESDAY"), "heading")
        assert titles.index(_encoded("חזרת הש\"ץ")) == titles.index(_encoded("עמידה")) + 1
    assert _encoded("חזרת הש\"ץ") not in _titles(_said("arvit", "TUESDAY"), "heading")


def test_the_silent_amida_has_no_kedusha_and_no_priestly_blessing():
    sections = {title: paragraphs for title, paragraphs, *_ in SERVICES["shacharit"]()}
    silent = " ".join(_letters(getattr(p, "text", p)) for p in sections[_encoded("עמידה")])
    repeated = " ".join(_letters(getattr(p, "text", p)) for p in sections[_encoded("חזרת הש\"ץ")])
    for words in ["נקדישך", "יברכך יהוה", "ברוך אל ההודאות"]:
        assert _encoded(words) not in silent, words
        assert _encoded(words) in repeated, words
    for words in ["אתה גבור", "שים שלום"]:
        assert _encoded(words) in silent
        assert _encoded(words) in repeated


def test_every_text_with_subheadings_belongs_to_a_service():
    parts = siddur_build.build_app_texts.siddur_build
    services = [parts.blessings.BOOK, parts.shacharit_sections.PARTS, parts.weekday_services.MINCHA_PARTS, parts.weekday_services.ARVIT_PARTS, parts.musaf_sections.PARTS]
    names = {part.file_name for service in services for part in service}
    assert all(name.removesuffix("_repetition") in names for name in siddur_build.subheadings.SUBHEADINGS)


def test_every_subheading_fits_on_the_round_screen():
    source = (siddur_build.build_app_texts.GENERATED / "GlyphMetrics.mc").read_text(encoding="utf-8")
    advances = siddur_build.stored_metrics.advances(source, "LARGE")
    for service in SERVICES:
        for _, paragraphs, *_ in SERVICES[service]():
            subheadings = [p.text for p in paragraphs if getattr(p, "kind", None) == siddur_build.note_markup.SUBHEADING]
            for text in subheadings:
                assert sum(advances[code] for code in text) <= WIDEST_SUBHEADING, text


def test_every_amida_and_every_repetition_keeps_the_closing_of_each_blessing():
    framing = ["מגן אברהם", "ונאמן אתה להחיות מתים", "מחיה המתים", "האל הקדוש", "המחזיר שכינתו לציון", "הטוב שמך ולך נאה להודות", "המברך את עמו ישראל בשלום"]
    weekday = ["חונן הדעת", "הרוצה בתשובה", "חנון המרבה לסלח", "גואל ישראל", "רופא חולי עמו ישראל", "מברך השנים", "מקבץ נדחי עמו ישראל",
               "מלך אוהב צדקה ומשפט", "שובר אויבים ומכניע", "משען ומבטח לצדיקים", "בונה ירושלים", "מצמיח קרן ישועה", "שומע תפלה"]
    for service, title, days in [
        ("shacharit", "עמידה", ["TUESDAY"]), ("shacharit", "חזרת הש\"ץ", ["TUESDAY"]),
        ("mincha", "עמידה", ["TUESDAY"]), ("mincha", "חזרת הש\"ץ", ["TUESDAY"]),
        ("arvit", "עמידה", ["TUESDAY"]),
        ("musaf", "מוסף לראש חודש", ["ROSH_CHODESH"]), ("musaf", "חזרת הש\"ץ", ["ROSH_CHODESH"]),
        ("musaf", "מוסף לחול המועד", ["CHOL_HAMOED_PESACH"]), ("musaf", "חזרת הש\"ץ", ["CHOL_HAMOED_PESACH"]),
    ]:
        for season in [[], ["REQUEST_RAIN"], ["MORID_HATAL"]]:
            shown = _said(service, *days, *season)
            start = shown.index(("heading", _encoded(title))) + 1
            following = [index for index in range(start, len(shown)) if shown[index][0] == "heading"]
            text = " ".join(text for _, text in shown[start:following[0]])
            for closing in framing + (weekday if service != "musaf" else []):
                assert _encoded(closing) in text, (service, title, season, closing)
