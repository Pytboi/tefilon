import Toybox.Lang;

module GregorianDays {
    const DAYS_PER_400_YEARS = 146097;
    const FEBRUARY = 2;
    const MARCH = 3;

    function isLeapYear(year as Number) as Boolean {
        return year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);
    }

    function fixedFromDate(year as Number, month as Number, day as Number) as Number {
        var priorYears = year - 1;
        var daysInPriorYears = 365 * priorYears + priorYears / 4 - priorYears / 100 + priorYears / 400;
        return daysInPriorYears + daysBeforeMonth(year, month) + day;
    }

    function daysBeforeMonth(year as Number, month as Number) as Number {
        var leapDayCorrection = 0;
        if (month > FEBRUARY) {
            leapDayCorrection = isLeapYear(year) ? -1 : -2;
        }
        return (367 * month - 362) / 12 + leapDayCorrection;
    }

    function dateFromFixed(fixed as Number) as Array<Number> {
        var year = yearContaining(fixed);
        var month = monthContaining(year, fixed);
        return [year, month, fixed - fixedFromDate(year, month, 1) + 1];
    }

    function yearContaining(fixed as Number) as Number {
        var estimate = fixed * 400 / DAYS_PER_400_YEARS;
        return fixedFromDate(estimate + 1, 1, 1) <= fixed ? estimate + 1 : estimate;
    }

    function monthContaining(year as Number, fixed as Number) as Number {
        var daysBeforeDate = fixed - fixedFromDate(year, 1, 1);
        var leapDayCorrection = 0;
        if (fixed >= fixedFromDate(year, MARCH, 1)) {
            leapDayCorrection = isLeapYear(year) ? 1 : 2;
        }
        return (12 * (daysBeforeDate + leapDayCorrection) + 373) / 367;
    }
}
