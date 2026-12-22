import datetime
import pathlib

import hdate.location
import hdate.zmanim

PLACES = [
    ("Jerusalem", 31.778, 35.235, "Asia/Jerusalem"),
    ("Tel Aviv", 32.0853, 34.7818, "Asia/Jerusalem"),
]
DATES = [
    datetime.date(2026, 9, 22),
    datetime.date(2026, 12, 21),
    datetime.date(2027, 3, 23),
    datetime.date(2027, 6, 21),
]
KEYS = ["netz_hachama", "shkia", "chatzot_hayom"]
OUTPUT = pathlib.Path(__file__).resolve().parent / "fixtures" / "ZmanimFixture.mc"


def utc_minutes(moment):
    utc = moment.astimezone(datetime.timezone.utc)
    return utc.hour * 60 + utc.minute + utc.second / 60


def row(place, date):
    name, latitude, longitude, timezone = place
    location = hdate.location.Location(name=name, latitude=latitude, longitude=longitude, timezone=timezone, altitude=0, diaspora=False)
    times = hdate.zmanim.Zmanim(date=date, location=location).zmanim
    values = ", ".join(f"{utc_minutes(times[key].local):.2f}" for key in KEYS)
    return f"        [{date.year}, {date.month}, {date.day}, {latitude}, {longitude}, {values}]"


def main():
    rows = ",\n".join(row(place, date) for place in PLACES for date in DATES)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(
        "import Toybox.Lang;\n\nmodule ZmanimFixture {\n    function rows() as Array {\n        return [\n" + rows + "\n        ];\n    }\n}\n",
        encoding="utf-8",
    )
    print(OUTPUT)


if __name__ == "__main__":
    main()
