import siddur_build.build_app_texts
import siddur_build.hebrew_codec

PRAYERS = [
    siddur_build.build_app_texts.shacharit_sections,
    siddur_build.build_app_texts.musaf_sections,
    siddur_build.build_app_texts.mincha_sections,
    siddur_build.build_app_texts.arvit_sections,
    siddur_build.build_app_texts.shaat_hadechak_sections,
]


def _has_marks(sections):
    texts = [text for title, paragraphs, *_ in sections for text in [title, *(getattr(p, "text", p) for p in paragraphs)]]
    return any(siddur_build.hebrew_codec.is_mark(code) for text in texts for code in text)


def _is_song_of_the_day(section):
    return section[0] == siddur_build.hebrew_codec.encode("שיר של יום")


def test_the_prayers_have_no_nikud_outside_the_song_of_the_day():
    for service in PRAYERS:
        assert not _has_marks([section for section in service() if not _is_song_of_the_day(section)]), service


def test_the_song_of_the_day_keeps_its_nikud_until_the_kaddish_after_it():
    for service in PRAYERS[:2]:
        title, paragraphs, *_ = next(section for section in service() if _is_song_of_the_day(section))
        kaddish = [getattr(p, "kind", None) for p in paragraphs].index("subheading")
        psalms = [p for p in paragraphs[:kaddish] if getattr(p, "kind", "prayer") == "prayer" and p != title]
        assert len(psalms) > 10
        assert all(_has_marks([(title, [psalm])]) for psalm in psalms)
        assert not _has_marks([(title, paragraphs[kaddish:])])


def test_tehillim_keeps_its_nikud():
    assert _has_marks(siddur_build.build_app_texts.tehillim_sections())


def test_a_name_that_was_vowelled_with_vavs_is_written_plainly():
    odd = siddur_build.hebrew_codec.encode("יוהוווהו")
    for service in PRAYERS:
        assert not any(odd in getattr(p, "text", p) for _, paragraphs, *_ in service() for p in paragraphs), service
