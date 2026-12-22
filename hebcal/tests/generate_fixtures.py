import datetime
import pathlib

import convertdate.hebrew
import hdate
import pyluach.dates

TESTS_DIR = pathlib.Path(__file__).parent
FIXTURES_DIR = TESTS_DIR / "fixtures"

NISAN, IYAR, SIVAN, TAMMUZ, AV, ELUL = 1, 2, 3, 4, 5, 6
TISHREI, CHESHVAN, KISLEV, TEVET, SHEVAT, ADAR, ADAR_II = 7, 8, 9, 10, 11, 12, 13

ROSH_CHODESH_NAME = "ראש חודש"
MODERN_HOLIDAY_FLAGS = {
    "yom_hashoah": "YOM_HASHOAH",
    "yom_hazikaron": "YOM_HAZIKARON",
    "yom_haatzmaut": "YOM_HAATZMAUT",
    "yom_yerushalayim": "YOM_YERUSHALAYIM",
}
MODERN_HOLIDAY_YEARS = range(5786, 5800)
MAJOR_FESTIVALS = {"Rosh Hashana", "Yom Kippur", "Succos", "Shmini Atzeres", "Simchas Torah", "Pesach", "Shavuos"}

NO_TACHANUN_DAYS_PENINEI_HALAKHAH_21_7 = [
    (ELUL, 29, 29),
    (TISHREI, 9, 9),
    (TISHREI, 11, 30),
    (CHESHVAN, 2, 2),
    (SHEVAT, 15, 15),
    (ADAR, 14, 15),
    (ADAR_II, 14, 15),
    (NISAN, 1, 30),
    (IYAR, 14, 14),
    (IYAR, 18, 18),
    (SIVAN, 1, 12),
    (AV, 9, 9),
    (AV, 15, 15),
]


def hebrew_date(year, month, day):
    return pyluach.dates.HebrewDate(year, month, day)


def months_of_year(year):
    return [m for m in range(1, 14) if month_exists(year, m)]


def month_exists(year, month):
    try:
        hebrew_date(year, month, 1)
        return True
    except ValueError:
        return False


def last_day_of_month(year, month):
    return 30 if exists(year, month, 30) else 29


def exists(year, month, day):
    try:
        hebrew_date(year, month, day)
        return True
    except ValueError:
        return False


def year_length(year):
    return hebrew_date(year + 1, 7, 1).to_pydate().toordinal() - hebrew_date(year, 7, 1).to_pydate().toordinal()


def first_year_with_length(length, start=5700):
    return next(y for y in range(start, 6000) if year_length(y) == length)


def date_row(year, month, day):
    heb = hebrew_date(year, month, day)
    greg = heb.to_pydate()
    assert convertdate.hebrew.from_gregorian(greg.year, greg.month, greg.day) == (year, month, day)
    assert hdate.HDateInfo(greg).hdate.day == day
    following = heb + 1
    preceding = heb - 1
    return [
        greg.year, greg.month, greg.day,
        year, month, day,
        int(month_exists(year, ADAR_II)),
        heb.weekday() - 1,
        last_day_of_month(year, month),
        following.year, following.month, following.day,
        preceding.year, preceding.month, preceding.day,
    ]


def date_conversion_specs():
    specs = []
    for year in (5786, 5787):
        for month in months_of_year(year):
            specs += [(year, month, 1), (year, month, last_day_of_month(year, month))]
    for length in sorted({year_length(y) for y in range(5700, 6000)}):
        year = first_year_with_length(length)
        specs += [(year, CHESHVAN, last_day_of_month(year, CHESHVAN)), (year, KISLEV, last_day_of_month(year, KISLEV))]
    for year in (5700, 5750, 5780, 5785, 5788, 5789, 5790, 5800, 5850, 5900, 5950, 5999, 6000):
        specs.append((year, TISHREI, 1))
    specs += [(5999, ELUL, 29), (5700, TISHREI, 1), (5787, ADAR, 29), (5784, ADAR_II, 29)]
    specs += gregorian_special_specs()
    return specs


def gregorian_special_specs():
    greg_dates = [datetime.date(2026, 12, 21), datetime.date(2028, 2, 29), datetime.date(2100, 3, 1), datetime.date(2000, 2, 29), datetime.date(1940, 9, 3), datetime.date(2240, 9, 30)]
    return [(h.year, h.month, h.day) for h in (pyluach.dates.GregorianDate(g.year, g.month, g.day).to_heb() for g in greg_dates)]


def new_year_rows():
    rows = []
    for year in range(5700, 6001):
        greg = hebrew_date(year, TISHREI, 1).to_pydate()
        rows += [year, greg.year, greg.month, greg.day]
    return rows


def hebrew_name_of_month(year, month):
    return hebrew_date(year, month, 1).month_name(hebrew=True)


def month_name_rows():
    return [[year, month, hebrew_name_of_month(year, month)] for year in (5786, 5787) for month in months_of_year(year)]


def info_for(year, month, day, israel):
    return hdate.HDateInfo(hebrew_date(year, month, day).to_pydate(), diaspora=not israel)


def hdate_types_and_names(info):
    return {h.type.name for h in info.holidays}, {h.name for h in info.holidays}


def in_no_tachanun_table(month, day):
    return any(m == month and first <= day <= last for m, first, last in NO_TACHANUN_DAYS_PENINEI_HALAKHAH_21_7)


def festival_is_chol_hamoed(heb, israel):
    festival = heb.festival(israel=israel)
    return festival in {"Succos", "Pesach"} and heb.festival(israel=israel, include_working_days=False) is None


def flag_names(year, month, day, israel):
    heb = hebrew_date(year, month, day)
    types, names = hdate_types_and_names(info_for(year, month, day, israel))
    festival = heb.festival(israel=israel, include_working_days=False)
    assert ("YOM_TOV" in types) == (festival in MAJOR_FESTIVALS), (year, month, day, israel, types, festival)
    flags = []
    if "ROSH_CHODESH" in types:
        flags.append("ROSH_CHODESH")
    if heb.weekday() == 7:
        flags.append("SHABBAT")
    if "YOM_TOV" in types:
        flags.append("YOM_TOV")
    is_chol_hamoed = festival_is_chol_hamoed(heb, israel)
    assert is_chol_hamoed == bool({"hol_hamoed_pesach", "hol_hamoed_sukkot", "hoshana_raba"} & names), (year, month, day, israel)
    if is_chol_hamoed:
        flags.append("CHOL_HAMOED")
    if "chanukah" in names:
        flags.append("CHANUKAH")
    if "purim" in names:
        flags.append("PURIM")
    if "shushan_purim" in names:
        flags.append("SHUSHAN_PURIM")
    if "FAST_DAY" in types:
        flags.append("PUBLIC_FAST")
    if month == TISHREI and day <= 10:
        flags.append("ASERET_YEMEI_TESHUVA")
    return add_no_tachanun(flags + modern_holiday_flags(year, month, day), month, day)


def modern_holiday_flags(year, month, day):
    _, names = hdate_types_and_names(info_for(year, month, day, True))
    return [flag for name, flag in MODERN_HOLIDAY_FLAGS.items() if name in names]


def add_no_tachanun(flags, month, day):
    always_without = {"SHABBAT", "ROSH_CHODESH", "YOM_TOV", "CHOL_HAMOED", "CHANUKAH", "YOM_HAATZMAUT", "YOM_YERUSHALAYIM"}
    if always_without & set(flags) or in_no_tachanun_table(month, day):
        return flags + ["NO_TACHANUN"]
    return flags


def omer_of(year, month, day, israel):
    return info_for(year, month, day, israel).omer.total_days


def chanukah_day_of(year, month, day):
    name = hebrew_date(year, month, day).holiday(prefix_day=True)
    return int(name.split()[0]) if name and name.endswith("Chanuka") else 0


def holiday_name_of(year, month, day, israel):
    name = hebrew_date(year, month, day).holiday(israel=israel, hebrew=True)
    if name:
        return name
    types, _ = hdate_types_and_names(info_for(year, month, day, israel))
    return ROSH_CHODESH_NAME if "ROSH_CHODESH" in types else None


def flag_row(year, month, day, israel):
    flags = " | ".join(f"DayFlags.{n}" for n in flag_names(year, month, day, israel)) or "0"
    name = holiday_name_of(year, month, day, israel)
    name_literal = "null" if name is None else f'"{name}"'
    return (
        f"[{year}, {month}, {day}, {str(israel).lower()}, {flags}, "
        f"{omer_of(year, month, day, israel)}, {chanukah_day_of(year, month, day)}, {name_literal}]"
    )


def interesting_days_of_year(year):
    days = []
    for month in months_of_year(year):
        for day in range(1, last_day_of_month(year, month) + 1):
            if is_interesting(year, month, day):
                days.append((year, month, day))
    return days


def is_interesting(year, month, day):
    for israel in (False, True):
        types, names = hdate_types_and_names(info_for(year, month, day, israel))
        if types - {"EREV_YOM_TOV", "MEMORIAL_DAY", "MODERN_HOLIDAY", "ISRAEL_NATIONAL_HOLIDAY"} or "chanukah" in names:
            return True
    return hebrew_date(year, month, day).holiday() is not None


def shabbat_postponement_specs():
    specs = []
    for month, day in ((TISHREI, 3), (TAMMUZ, 17), (AV, 9), (ADAR, 13), (ADAR_II, 13)):
        year = first_year_where_shabbat(month, day)
        specs += [(year, month, d) for d in (day - 2, day - 1, day, day + 1, day + 2) if exists(year, month, d)]
    return specs


def first_year_where_shabbat(month, day):
    return next(y for y in range(5786, 6000) if exists(y, month, day) and hebrew_date(y, month, day).weekday() == 7)


def chanukah_specs():
    specs = []
    for kislev_days in (29, 30):
        year = next(y for y in range(5786, 6000) if last_day_of_month(y, KISLEV) == kislev_days)
        specs += [(year, KISLEV, d) for d in range(24, kislev_days + 1)]
        specs += [(year, TEVET, d) for d in range(1, 5)]
    return specs


def omer_specs():
    pairs = [(NISAN, 15), (NISAN, 16), (NISAN, 30), (IYAR, 1), (IYAR, 18), (IYAR, 29), (SIVAN, 1), (SIVAN, 5), (SIVAN, 6), (SIVAN, 7)]
    return [(5786, m, d) for m, d in pairs]


def plain_day_specs():
    return [(5786, CHESHVAN, 5), (5786, SHEVAT, 4), (5786, TEVET, 20), (5787, TAMMUZ, 5), (5787, ELUL, 10), (5787, ADAR, 20)]


def tachanun_boundary_specs():
    pairs = [(ELUL, 28), (ELUL, 29), (TISHREI, 8), (TISHREI, 9), (TISHREI, 11), (TISHREI, 14), (TISHREI, 29), (NISAN, 14), (NISAN, 29),
             (IYAR, 13), (IYAR, 15), (IYAR, 17), (IYAR, 19), (SIVAN, 12), (SIVAN, 13), (AV, 14), (AV, 16), (SHEVAT, 14), (SHEVAT, 16), (ADAR, 16)]
    return [(5786, m, d) for m, d in pairs]


def modern_holiday_specs():
    specs = []
    for year in MODERN_HOLIDAY_YEARS:
        for month in (NISAN, IYAR):
            for day in range(1, last_day_of_month(year, month) + 1):
                if modern_holiday_flags(year, month, day):
                    specs += [(year, month, d) for d in (day - 1, day, day + 1) if exists(year, month, d)]
    return specs


def cheshvan_specs():
    return [(5786, CHESHVAN, d) for d in (1, 2, 3)]


def flag_specs():
    base = interesting_days_of_year(5786) + interesting_days_of_year(5787)
    extra = shabbat_postponement_specs() + chanukah_specs() + omer_specs() + plain_day_specs() + tachanun_boundary_specs() + modern_holiday_specs() + cheshvan_specs()
    seen = []
    for spec in base + extra:
        if spec not in seen:
            seen.append(spec)
    return seen


def flag_rows():
    rows = []
    for year, month, day in flag_specs():
        diaspora = flag_row(year, month, day, False)
        israel = flag_row(year, month, day, True)
        rows += [diaspora] if diaspora == israel.replace("true", "false") else [diaspora, israel]
    return rows


def format_number_row(row):
    return "[" + ", ".join(str(v) for v in row) + "]"


def write_hebrew_date_fixture():
    rows = [date_row(*spec) for spec in dict.fromkeys(date_conversion_specs())]
    lines = ",\n".join(f"            {format_number_row(r)}" for r in rows)
    new_years = new_year_rows()
    new_year_lines = ",\n".join(
        "            " + ", ".join(str(v) for v in new_years[i:i + 4]) for i in range(0, len(new_years), 4)
    )
    text = f"""import Toybox.Lang;

module HebrewDateFixture {{
    function dateRows() as Array<Array<Number>> {{
        return [
{lines}
        ] as Array<Array<Number>>;
    }}

    function newYearRows() as Array<Number> {{
        return [
{new_year_lines}
        ] as Array<Number>;
    }}
}}
"""
    (FIXTURES_DIR / "HebrewDateFixture.mc").write_text(text, encoding="utf-8")


def write_day_flags_fixture():
    rows = ",\n".join(f"            {r}" for r in flag_rows())
    text = f"""import Toybox.Lang;

module DayFlagsFixture {{
    function rows() as Array<Array<Object?>> {{
        return [
{rows}
        ] as Array<Array<Object?>>;
    }}
}}
"""
    (FIXTURES_DIR / "DayFlagsFixture.mc").write_text(text, encoding="utf-8")


def write_month_name_fixture():
    rows = ",\n".join(f'            [{y}, {m}, "{n}"]' for y, m, n in month_name_rows())
    text = f"""import Toybox.Lang;

module MonthNameFixture {{
    function rows() as Array<Array<Object?>> {{
        return [
{rows}
        ] as Array<Array<Object?>>;
    }}
}}
"""
    (FIXTURES_DIR / "MonthNameFixture.mc").write_text(text, encoding="utf-8")


def observed_day(year, month, flag):
    days = [d for d in range(1, last_day_of_month(year, month) + 1) if flag in modern_holiday_flags(year, month, d)]
    assert len(days) == 1, (year, month, flag, days)
    return days[0]


def modern_holiday_row(year):
    return [year, observed_day(year, NISAN, "YOM_HASHOAH"), observed_day(year, IYAR, "YOM_HAZIKARON"),
            observed_day(year, IYAR, "YOM_HAATZMAUT"), observed_day(year, IYAR, "YOM_YERUSHALAYIM")]


def write_modern_holiday_fixture():
    rows = ",\n".join(f"        {modern_holiday_row(year)}" for year in range(5750, 5951))
    text = f"""import Toybox.Lang;

module ModernHolidayFixture {{
    function rows() as Array {{
        return [
{rows}
        ];
    }}
}}
"""
    (FIXTURES_DIR / "ModernHolidayFixture.mc").write_text(text, encoding="utf-8")


def main():
    FIXTURES_DIR.mkdir(exist_ok=True)
    write_hebrew_date_fixture()
    write_day_flags_fixture()
    write_month_name_fixture()
    write_modern_holiday_fixture()


if __name__ == "__main__":
    main()
