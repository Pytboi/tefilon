import Toybox.Lang;

module HebrewDate {
    const SATURDAY = 6;
    const DAYS_PER_WEEK = 7;
    const ALWAYS_29_DAY_MONTHS_MASK = 9300;

    function fromGregorian(gregorianYear as Number, gregorianMonth as Number, gregorianDay as Number) as Array {
        return fromFixed(GregorianDays.fixedFromDate(gregorianYear, gregorianMonth, gregorianDay));
    }

    function toGregorian(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Array<Number> {
        return GregorianDays.dateFromFixed(toFixed(hebrewYear, hebrewMonth, hebrewDay));
    }

    function toFixed(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Number {
        return HebrewYear.newYearFixed(hebrewYear) + HebrewMonths.daysBefore(hebrewYear, hebrewMonth) + hebrewDay - 1;
    }

    function fromFixed(fixed as Number) as Array {
        var year = HebrewYear.yearContaining(fixed);
        var month = HebrewMonths.TISHREI;
        var remaining = fixed - HebrewYear.newYearFixed(year);
        while (remaining >= daysInMonth(year, month)) {
            remaining -= daysInMonth(year, month);
            month = HebrewMonths.after(year, month);
        }
        return [year, month, remaining + 1, isLeapYear(year)];
    }

    function weekday(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Number {
        return toFixed(hebrewYear, hebrewMonth, hebrewDay) % DAYS_PER_WEEK;
    }

    function isLeapYear(hebrewYear as Number) as Boolean {
        return (7 * hebrewYear + 1) % 19 < 7;
    }

    function daysInMonth(hebrewYear as Number, hebrewMonth as Number) as Number {
        if (hebrewMonth == HebrewMonths.CHESHVAN) {
            return HebrewYear.hasLongCheshvan(hebrewYear) ? 30 : 29;
        }
        if (hebrewMonth == HebrewMonths.KISLEV) {
            return HebrewYear.hasShortKislev(hebrewYear) ? 29 : 30;
        }
        if (hebrewMonth == HebrewMonths.ADAR) {
            return isLeapYear(hebrewYear) ? 30 : 29;
        }
        return ((ALWAYS_29_DAY_MONTHS_MASK >> hebrewMonth) & 1) == 1 ? 29 : 30;
    }

    function nextDay(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Array {
        if (hebrewDay < daysInMonth(hebrewYear, hebrewMonth)) {
            return [hebrewYear, hebrewMonth, hebrewDay + 1, isLeapYear(hebrewYear)];
        }
        var year = hebrewMonth == HebrewMonths.ELUL ? hebrewYear + 1 : hebrewYear;
        return [year, HebrewMonths.after(hebrewYear, hebrewMonth), 1, isLeapYear(year)];
    }

    function previousDay(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Array {
        if (hebrewDay > 1) {
            return [hebrewYear, hebrewMonth, hebrewDay - 1, isLeapYear(hebrewYear)];
        }
        var year = hebrewMonth == HebrewMonths.TISHREI ? hebrewYear - 1 : hebrewYear;
        var month = HebrewMonths.before(hebrewYear, hebrewMonth);
        return [year, month, daysInMonth(year, month), isLeapYear(year)];
    }
}
