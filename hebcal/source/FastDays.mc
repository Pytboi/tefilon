import Toybox.Lang;

module FastDays {
    const ESTHER_MOVE_WHEN_ON_SHABBAT = -2;
    const OTHER_MOVE_WHEN_ON_SHABBAT = 1;

    function isFastDay(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Boolean {
        var scheduledDay = scheduledFastDay(hebrewYear, hebrewMonth);
        return scheduledDay != 0 && hebrewDay == observedDay(hebrewYear, hebrewMonth, scheduledDay);
    }

    function scheduledFastDay(hebrewYear as Number, hebrewMonth as Number) as Number {
        switch (hebrewMonth) {
            case HebrewMonths.TISHREI:
                return 3;
            case HebrewMonths.TEVET:
                return 10;
            case HebrewMonths.TAMMUZ:
                return 17;
            case HebrewMonths.AV:
                return 9;
        }
        return hebrewMonth == HebrewMonths.purimMonth(hebrewYear) ? 13 : 0;
    }

    function observedDay(hebrewYear as Number, hebrewMonth as Number, scheduledDay as Number) as Number {
        if (HebrewDate.weekday(hebrewYear, hebrewMonth, scheduledDay) != HebrewDate.SATURDAY) {
            return scheduledDay;
        }
        var isEsther = hebrewMonth == HebrewMonths.purimMonth(hebrewYear);
        return scheduledDay + (isEsther ? ESTHER_MOVE_WHEN_ON_SHABBAT : OTHER_MOVE_WHEN_ON_SHABBAT);
    }
}
