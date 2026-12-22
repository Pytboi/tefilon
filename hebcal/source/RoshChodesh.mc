import Toybox.Lang;

module RoshChodesh {
    const LONG_MONTH_LAST_DAY = 30;

    function includes(hebrewMonth as Number, hebrewDay as Number) as Boolean {
        var isSecondDay = hebrewDay == 1 && hebrewMonth != HebrewMonths.TISHREI;
        return hebrewDay == LONG_MONTH_LAST_DAY || isSecondDay;
    }
}
