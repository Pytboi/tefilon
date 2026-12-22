import Toybox.Lang;

module PrayerSeason {
    const FIRST_DAY_OF_RAIN_REQUEST_IN_ISRAEL = 7;
    const LAST_DAY_OF_RAIN_REQUEST = 14;
    const FIRST_DAY_OF_DEW_IN_NISAN = 16;
    const LAST_DAY_OF_DEW_IN_TISHREI = 22;
    const DECEMBER = 12;

    function moridHatal(hebrewMonth as Number, hebrewDay as Number) as Boolean {
        if (hebrewMonth == HebrewMonths.NISAN) {
            return hebrewDay >= FIRST_DAY_OF_DEW_IN_NISAN;
        }
        if (hebrewMonth == HebrewMonths.TISHREI) {
            return hebrewDay <= LAST_DAY_OF_DEW_IN_TISHREI;
        }
        return hebrewMonth <= HebrewMonths.ELUL;
    }

    function requestsRain(hebrewMonth as Number, hebrewDay as Number, gregorianYear as Number, gregorianMonth as Number, gregorianDay as Number, inIsrael as Boolean) as Boolean {
        if (hebrewMonth == HebrewMonths.NISAN) {
            return hebrewDay <= LAST_DAY_OF_RAIN_REQUEST;
        }
        if (hebrewMonth == HebrewMonths.CHESHVAN) {
            return inIsrael && hebrewDay >= FIRST_DAY_OF_RAIN_REQUEST_IN_ISRAEL;
        }
        if (hebrewMonth == HebrewMonths.KISLEV) {
            return inIsrael || isOnOrAfterDecemberFourth(gregorianYear, gregorianMonth, gregorianDay);
        }
        return hebrewMonth >= HebrewMonths.TEVET;
    }

    function isOnOrAfterDecemberFourth(gregorianYear as Number, gregorianMonth as Number, gregorianDay as Number) as Boolean {
        return gregorianMonth == DECEMBER && gregorianDay >= firstDayOfRainRequestAbroad(gregorianYear);
    }

    function firstDayOfRainRequestAbroad(gregorianYear as Number) as Number {
        return GregorianDays.isLeapYear(gregorianYear + 1) ? 5 : 4;
    }
}
