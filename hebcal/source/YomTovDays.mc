import Toybox.Lang;

module YomTovDays {
    function isYomTov(hebrewMonth as Number, hebrewDay as Number, inIsrael as Boolean) as Boolean {
        if (isYomTovEverywhere(hebrewMonth, hebrewDay)) {
            return true;
        }
        return !inIsrael && isExtraDayOutsideIsrael(hebrewMonth, hebrewDay);
    }

    function isYomTovEverywhere(hebrewMonth as Number, hebrewDay as Number) as Boolean {
        switch (hebrewMonth) {
            case HebrewMonths.TISHREI:
                return hebrewDay <= 2 || hebrewDay == 10 || hebrewDay == 15 || hebrewDay == 22;
            case HebrewMonths.NISAN:
                return hebrewDay == 15 || hebrewDay == 21;
            case HebrewMonths.SIVAN:
                return hebrewDay == 6;
        }
        return false;
    }

    function isExtraDayOutsideIsrael(hebrewMonth as Number, hebrewDay as Number) as Boolean {
        switch (hebrewMonth) {
            case HebrewMonths.TISHREI:
                return hebrewDay == 16 || hebrewDay == 23;
            case HebrewMonths.NISAN:
                return hebrewDay == 16 || hebrewDay == 22;
            case HebrewMonths.SIVAN:
                return hebrewDay == 7;
        }
        return false;
    }

    function isCholHamoed(hebrewMonth as Number, hebrewDay as Number, inIsrael as Boolean) as Boolean {
        var firstDay = inIsrael ? 16 : 17;
        if (hebrewMonth == HebrewMonths.TISHREI) {
            return hebrewDay >= firstDay && hebrewDay <= 21;
        }
        return hebrewMonth == HebrewMonths.NISAN && hebrewDay >= firstDay && hebrewDay <= 20;
    }
}
