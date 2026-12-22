import Toybox.Lang;

module HolidayNames {
    const ROSH_CHODESH = "ראש חודש";

    function ofFast(hebrewMonth as Number) as String {
        switch (hebrewMonth) {
            case HebrewMonths.TISHREI:
                return "צום גדליה";
            case HebrewMonths.TEVET:
                return "י׳ בטבת";
            case HebrewMonths.TAMMUZ:
                return "י״ז בתמוז";
            case HebrewMonths.AV:
                return "ט׳ באב";
        }
        return "תענית אסתר";
    }

    function ofFestival(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number, inIsrael as Boolean) as String or Null {
        switch (hebrewMonth) {
            case HebrewMonths.TISHREI:
                return inTishrei(hebrewDay, inIsrael);
            case HebrewMonths.NISAN:
                return inNisan(hebrewDay, inIsrael);
            case HebrewMonths.IYAR:
                return inIyar(hebrewDay);
            case HebrewMonths.SIVAN:
                return inSivan(hebrewDay, inIsrael);
        }
        return inRemainingMonths(hebrewYear, hebrewMonth, hebrewDay);
    }

    function inNisan(hebrewDay as Number, inIsrael as Boolean) as String or Null {
        var lastDay = inIsrael ? 21 : 22;
        return hebrewDay >= 15 && hebrewDay <= lastDay ? "פסח" : null;
    }

    function inSivan(hebrewDay as Number, inIsrael as Boolean) as String or Null {
        return hebrewDay == 6 || (hebrewDay == 7 && !inIsrael) ? "שבועות" : null;
    }

    function inRemainingMonths(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as String or Null {
        if (hebrewMonth == HebrewMonths.AV && hebrewDay == 15) {
            return "ט״ו באב";
        }
        if (hebrewMonth == HebrewMonths.SHEVAT && hebrewDay == 15) {
            return "ט״ו בשבט";
        }
        return inKislevTevetOrAdar(hebrewYear, hebrewMonth, hebrewDay);
    }

    function inTishrei(hebrewDay as Number, inIsrael as Boolean) as String or Null {
        if (hebrewDay <= 2) {
            return "ראש השנה";
        }
        return hebrewDay == 10 ? "יום כיפור" : inSukkot(hebrewDay, inIsrael);
    }

    function inSukkot(hebrewDay as Number, inIsrael as Boolean) as String or Null {
        if (hebrewDay >= 15 && hebrewDay <= 21) {
            return "סוכות";
        }
        if (hebrewDay == 22) {
            return "שמיני עצרת";
        }
        return hebrewDay == 23 && !inIsrael ? "שמחת תורה" : null;
    }
    function inIyar(hebrewDay as Number) as String or Null {
        if (hebrewDay == 14) {
            return "פסח שני";
        }
        return hebrewDay == 18 ? "ל״ג בעומר" : null;
    }

    function inKislevTevetOrAdar(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as String or Null {
        if (DayFlags.chanukahDay(hebrewYear, hebrewMonth, hebrewDay) > 0) {
            return "חנוכה";
        }
        if (PurimDays.isPurim(hebrewYear, hebrewMonth, hebrewDay)) {
            return "פורים";
        }
        if (PurimDays.isShushanPurim(hebrewYear, hebrewMonth, hebrewDay)) {
            return "שושן פורים";
        }
        return PurimDays.isPurimKatan(hebrewYear, hebrewMonth, hebrewDay) ? "פורים קטן" : null;
    }
}
