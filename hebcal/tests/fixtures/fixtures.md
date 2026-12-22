# Recorded fixtures

The three `.mc` files here are written by `tests/generate_fixtures.py` (`python tests/generate_fixtures.py`) and are not edited by hand. Every row is one line.

- `HebrewDateFixture.dateRows`: `[gYear, gMonth, gDay, hYear, hMonth, hDay, isLeap, weekday(0=Sunday), daysInMonth, nextY, nextM, nextD, prevY, prevM, prevD]`, recorded from `pyluach` and cross-checked against `convertdate` and `hdate`. Months are numbered Nisan=1 … Elul=6, Tishrei=7 … Adar=12 (Adar I in a leap year), Adar II=13.
- `HebrewDateFixture.newYearRows`: flat groups of four, `hYear, gYear, gMonth, gDay` of 1 Tishrei for every year 5700 to 6000, from `pyluach`.
- `DayFlagsFixture.rows`: `[hYear, hMonth, hDay, inIsrael, flags, omerDay, chanukahDay, name or null]`. Flags come from `hdate` (Rosh Chodesh, Yom Tov, Chol Hamoed, Chanukah, Purim, Shushan Purim, fasts) and `pyluach` (Shabbat, names, Chanukah day); the generator asserts the two libraries agree on Yom Tov and Chol Hamoed. Names are `pyluach` Hebrew names; "ראש חודש" is added when nothing else is named.
- `ASERET_YEMEI_TESHUVA` is 1 to 10 Tishrei by definition.
- `NO_TACHANUN` has no library source. It is recorded from Peninei Halakhah, Prayer 21:7 (https://ph.yhb.org.il/en/02-21-07/): Shabbat, Yom Tov, Chol Hamoed, Rosh Chodesh, Chanukah, 29 Elul, 9 Tishrei, 11 to 30 Tishrei, 15 Shevat, 14 and 15 of Adar (and of Adar I), all Nisan, 14 and 18 Iyar, 1 to 12 Sivan, 9 and 15 Av. Yom HaAtzmaut and Yom Yerushalayim are not included.
- `MonthNameFixture.rows`: `[hYear, hMonth, name]` from `pyluach` for a regular year (5786) and a leap year (5787).
