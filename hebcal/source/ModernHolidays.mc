import Toybox.Lang;

module ModernHolidays {
    const YOM_YERUSHALAYIM_DAY = 28;
    const YOM_HASHOAH_DATE = 27;
    const YOM_HAATZMAUT_DATE = 5;
    const FRIDAY = 5;
    const SUNDAY = 0;
    const MONDAY = 1;
    const FIRST_YEAR_WITH_MONDAY_POSTPONEMENT = 5764;

    function yomHashoahDay(hebrewYear as Number) as Number {
        var weekday = HebrewDate.weekday(hebrewYear, HebrewMonths.NISAN, YOM_HASHOAH_DATE);
        if (weekday == FRIDAY) {
            return YOM_HASHOAH_DATE - 1;
        }
        return weekday == SUNDAY ? YOM_HASHOAH_DATE + 1 : YOM_HASHOAH_DATE;
    }

    function yomHaatzmautDay(hebrewYear as Number) as Number {
        var weekday = HebrewDate.weekday(hebrewYear, HebrewMonths.IYAR, YOM_HAATZMAUT_DATE);
        if (weekday == FRIDAY) {
            return YOM_HAATZMAUT_DATE - 1;
        }
        if (weekday == HebrewDate.SATURDAY) {
            return YOM_HAATZMAUT_DATE - 2;
        }
        return weekday == MONDAY && hebrewYear >= FIRST_YEAR_WITH_MONDAY_POSTPONEMENT ? YOM_HAATZMAUT_DATE + 1 : YOM_HAATZMAUT_DATE;
    }

    function yomHazikaronDay(hebrewYear as Number) as Number {
        return yomHaatzmautDay(hebrewYear) - 1;
    }

    function flagsFor(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Number {
        if (hebrewMonth == HebrewMonths.NISAN) {
            return hebrewDay == yomHashoahDay(hebrewYear) ? DayFlags.YOM_HASHOAH : 0;
        }
        return hebrewMonth == HebrewMonths.IYAR ? iyarFlags(hebrewYear, hebrewDay) : 0;
    }

    function iyarFlags(hebrewYear as Number, hebrewDay as Number) as Number {
        return DayFlags.bitWhen(hebrewDay == yomHazikaronDay(hebrewYear), DayFlags.YOM_HAZIKARON)
            | DayFlags.bitWhen(hebrewDay == yomHaatzmautDay(hebrewYear), DayFlags.YOM_HAATZMAUT)
            | DayFlags.bitWhen(hebrewDay == YOM_YERUSHALAYIM_DAY, DayFlags.YOM_YERUSHALAYIM);
    }
}
