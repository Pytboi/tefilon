import Toybox.Lang;

module HebrewYear {
    const CREATION_EPOCH_FIXED = -1373427;
    const FIRST_MOLAD_PARTS = 12084;
    const MONTH_REMAINDER_PARTS = 13753;
    const PARTS_PER_DAY = 25920;
    const DAYS_PER_19_YEARS = 6940;
    const LONG_FOLLOWING_YEAR_DAYS = 356;
    const SHORT_PRECEDING_YEAR_DAYS = 382;

    function monthsBefore(year as Number) as Number {
        return (235 * year - 234) / 19;
    }

    function daysBeforeDelays(year as Number) as Number {
        var months = monthsBefore(year);
        var parts = FIRST_MOLAD_PARTS + MONTH_REMAINDER_PARTS * months;
        var days = 29 * months + parts / PARTS_PER_DAY;
        return (3 * (days + 1)) % 7 < 3 ? days + 1 : days;
    }

    function yearLengthCorrection(year as Number) as Number {
        var preceding = daysBeforeDelays(year - 1);
        var current = daysBeforeDelays(year);
        if (daysBeforeDelays(year + 1) - current == LONG_FOLLOWING_YEAR_DAYS) {
            return 2;
        }
        return current - preceding == SHORT_PRECEDING_YEAR_DAYS ? 1 : 0;
    }

    function newYearFixed(year as Number) as Number {
        return CREATION_EPOCH_FIXED + daysBeforeDelays(year) + yearLengthCorrection(year);
    }

    function lengthInDays(year as Number) as Number {
        return newYearFixed(year + 1) - newYearFixed(year);
    }

    function hasLongCheshvan(year as Number) as Boolean {
        return lengthInDays(year) % 10 == 5;
    }

    function hasShortKislev(year as Number) as Boolean {
        return lengthInDays(year) % 10 == 3;
    }

    function yearContaining(fixed as Number) as Number {
        var year = (fixed - CREATION_EPOCH_FIXED) * 19 / DAYS_PER_19_YEARS + 1;
        while (newYearFixed(year + 1) <= fixed) {
            year++;
        }
        while (newYearFixed(year) > fixed) {
            year--;
        }
        return year;
    }
}
