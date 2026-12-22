import siddur_build.sefaria_text


def test_html_tags_are_removed():
    assert siddur_build.sefaria_text.clean("<b>שָׁלוֹם</b> <i>עֲלֵיכֶם</i>") == "שָׁלוֹם עֲלֵיכֶם"


def test_open_and_closed_section_markers_are_removed():
    assert siddur_build.sefaria_text.clean("וַיְדַבֵּר {פ} וַיֹּאמֶר {ס}") == "וַיְדַבֵּר וַיֹּאמֶר"


def test_paseq_is_removed_and_spaces_are_collapsed():
    assert siddur_build.sefaria_text.clean("לְדָוִ֨ד ׀  מִזְמ֗וֹר") == "לְדָוִ֨ד מִזְמ֗וֹר"


def test_html_entities_become_text():
    assert siddur_build.sefaria_text.clean("א&nbsp;ב&thinsp;ג") == "א ב ג"


def test_bracketed_verse_references_are_removed():
    assert siddur_build.sefaria_text.clean("(במדבר כ״ה:י׳) וידבר") == "וידבר"


def test_nested_chapters_flatten_in_order():
    nested = [["א", "ב"], ["ג"]]
    assert list(siddur_build.sefaria_text.flatten(nested)) == ["א", "ב", "ג"]


def test_nikud_is_removed_when_asked():
    assert siddur_build.sefaria_text.without_nikud("וַיְדַבֵּר יְיָ") == "וידבר יי"


def test_ketiv_is_dropped_and_qere_is_read():
    raw = 'שׁוֹרְרָ֑י <span class="mam-kq"><span class="mam-kq-k">(הושר)</span> <span class="mam-kq-q">[הַיְשַׁ֖ר]</span></span> לְפָנַ֣י'
    assert siddur_build.sefaria_text.clean(raw) == "שׁוֹרְרָ֑י הַיְשַׁ֖ר לְפָנַ֣י"


def test_ascii_bar_used_as_paseq_is_removed():
    assert siddur_build.sefaria_text.clean("נָטָף | וּשְׁחֵלֶת") == "נָטָף וּשְׁחֵלֶת"
