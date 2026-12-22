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


def test_the_prayers_have_no_nikud():
    for service in PRAYERS:
        assert not _has_marks(service()), service


def test_tehillim_keeps_its_nikud():
    assert _has_marks(siddur_build.build_app_texts.tehillim_sections())


def test_a_name_that_was_vowelled_with_vavs_is_written_plainly():
    odd = siddur_build.hebrew_codec.encode("יוהוווהו")
    for service in PRAYERS:
        assert not any(odd in getattr(p, "text", p) for _, paragraphs, *_ in service() for p in paragraphs), service
