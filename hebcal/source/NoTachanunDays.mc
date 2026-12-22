import Toybox.Lang;

module NoTachanunDays {
    const LAST_DAY_OF_CHESHVAN_WITHOUT_TACHANUN = 2;

    function isOnCalendarDate(hebrewMonth as Number, hebrewDay as Number) as Boolean {
        switch (hebrewMonth) {
            case HebrewMonths.NISAN:
                return true;
            case HebrewMonths.IYAR:
                return hebrewDay == 14 || hebrewDay == 18;
            case HebrewMonths.SIVAN:
                return hebrewDay <= 12;
            case HebrewMonths.AV:
                return hebrewDay == 9 || hebrewDay == 15;
            case HebrewMonths.SHEVAT:
                return hebrewDay == 15;
            case HebrewMonths.CHESHVAN:
                return hebrewDay == LAST_DAY_OF_CHESHVAN_WITHOUT_TACHANUN;
        }
        return isAroundHighHolidaysOrPurim(hebrewMonth, hebrewDay);
    }

    function isAroundHighHolidaysOrPurim(hebrewMonth as Number, hebrewDay as Number) as Boolean {
        if (hebrewMonth == HebrewMonths.ADAR || hebrewMonth == HebrewMonths.ADAR_II) {
            return hebrewDay == 14 || hebrewDay == 15;
        }
        if (hebrewMonth == HebrewMonths.TISHREI) {
            return hebrewDay == 9 || hebrewDay >= 11;
        }
        return hebrewMonth == HebrewMonths.ELUL && hebrewDay == 29;
    }
}
