import Toybox.Lang;

module HebrewMonths {
    const NISAN = 1;
    const IYAR = 2;
    const SIVAN = 3;
    const TAMMUZ = 4;
    const AV = 5;
    const ELUL = 6;
    const TISHREI = 7;
    const CHESHVAN = 8;
    const KISLEV = 9;
    const TEVET = 10;
    const SHEVAT = 11;
    const ADAR = 12;
    const ADAR_II = 13;

    function after(year as Number, month as Number) as Number {
        if (month == ELUL) {
            return TISHREI;
        }
        var endsTheYear = month == ADAR_II || (month == ADAR && !HebrewDate.isLeapYear(year));
        return endsTheYear ? NISAN : month + 1;
    }

    function before(year as Number, month as Number) as Number {
        if (month == TISHREI) {
            return ELUL;
        }
        return month == NISAN ? purimMonth(year) : month - 1;
    }

    function purimMonth(year as Number) as Number {
        return HebrewDate.isLeapYear(year) ? ADAR_II : ADAR;
    }

    function daysBefore(year as Number, month as Number) as Number {
        var days = 0;
        for (var current = TISHREI; current != month; current = after(year, current)) {
            days += HebrewDate.daysInMonth(year, current);
        }
        return days;
    }
}
