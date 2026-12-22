import siddur_build.hebrew_codec
import siddur_build.hebrew_numeral
import siddur_build.text_resources
import siddur_build.visual_order

MONTH_NAMES = {
    1: "ניסן", 2: "אייר", 3: "סיון", 4: "תמוז", 5: "אב", 6: "אלול", 7: "תשרי",
    8: "חשון", 9: "כסלו", 10: "טבת", 11: "שבט", 12: "אדר", 13: "אדר ב׳",
}
LEAP_ADAR_FIRST = "אדר א׳"
LEAP_ADAR_FIRST_INDEX = 14
IN_MONTH = "ב"
FIRST_YEAR = 5786
LAST_YEAR = 5840
LAST_DAY = 30


def day_label(day):
    return siddur_build.hebrew_numeral.with_marks(siddur_build.hebrew_numeral.of(day))


def year_label(year):
    return siddur_build.hebrew_numeral.with_marks(siddur_build.hebrew_numeral.of(year % 1000))


def visual_labels():
    month_texts = {month: IN_MONTH + name for month, name in MONTH_NAMES.items()}
    month_texts[LEAP_ADAR_FIRST_INDEX] = IN_MONTH + LEAP_ADAR_FIRST
    return {
        "days": {day: _visual(day_label(day)) for day in range(1, LAST_DAY + 1)},
        "months": {month: _visual(text) for month, text in month_texts.items()},
        "years": {year: _visual(year_label(year)) for year in range(FIRST_YEAR, LAST_YEAR + 1)},
    }


def monkey_c_source():
    labels = visual_labels()
    return "\n".join([
        "import Toybox.Lang;",
        "",
        "module HebrewLabels {",
        f"    const FIRST_YEAR = {FIRST_YEAR};",
        f"    const LAST_YEAR = {LAST_YEAR};",
        f"    const LEAP_ADAR_FIRST_INDEX = {LEAP_ADAR_FIRST_INDEX};",
        f"    const DAYS = {_array(labels['days'], 1, LAST_DAY)};",
        f"    const MONTHS = {_array(labels['months'], 1, LEAP_ADAR_FIRST_INDEX)};",
        f"    const YEARS = {_array(labels['years'], FIRST_YEAR, LAST_YEAR, offset=FIRST_YEAR)};",
        "",
        "    function dateLine(year as Number, month as Number, day as Number) as String {",
        "        if (year < FIRST_YEAR || year > LAST_YEAR) {",
        '            return "";',
        "        }",
        "        var monthIndex = month == 12 && HebrewDate.isLeapYear(year) ? LEAP_ADAR_FIRST_INDEX : month;",
        '        return YEARS[year - FIRST_YEAR] + " " + MONTHS[monthIndex] + " " + DAYS[day];',
        "    }",
        "}",
        "",
    ])


def _visual(text):
    return siddur_build.visual_order.to_visual(siddur_build.hebrew_codec.encode(text))


def _array(labels, first, last, offset=0):
    items = ['""'] * (first - offset) + [siddur_build.text_resources.monkey_c_string(labels[number]) for number in range(first, last + 1)]
    return "[" + ", ".join(items) + "]"
