import Toybox.Lang;

module PrayerCalendar {
    const ISRAEL_DAYS = DayFlags.YOM_HAATZMAUT | DayFlags.YOM_YERUSHALAYIM;
    const DAY_AFTER_KIPPUR = 11;
    const FIRST_COUNTED_SUKKOT_DAY_OF_MONTH = 16;

    function flagsFor(gregorianYear as Number, gregorianMonth as Number, gregorianDay as Number, inIsrael as Boolean, inJerusalem as Boolean) as Number {
        var date = HebrewDate.fromGregorian(gregorianYear, gregorianMonth, gregorianDay);
        var month = date[1] as Number;
        var day = date[2] as Number;
        var calendar = DayFlags.forDate(date[0] as Number, month, day, inIsrael);
        var weekday = HebrewDate.weekday(date[0] as Number, month, day);
        return weekdayFlags(weekday)
            | seasonFlags(month, day, gregorianYear, gregorianMonth, gregorianDay, inIsrael)
            | festivalFlags(calendar, month, day, inJerusalem)
            | fastFlags(calendar, month, day)
            | leapYearFlag(date[0] as Number);
    }

    function eveningFlagsFor(gregorianYear as Number, gregorianMonth as Number, gregorianDay as Number, inIsrael as Boolean, inJerusalem as Boolean) as Number {
        var tomorrow = GregorianDays.dateFromFixed(GregorianDays.fixedFromDate(gregorianYear, gregorianMonth, gregorianDay) + 1);
        var next = flagsFor(tomorrow[0], tomorrow[1], tomorrow[2], inIsrael, inJerusalem);
        var wasRestDay = isRestDay(gregorianYear, gregorianMonth, gregorianDay, inIsrael);
        return next | motzeiFlag(wasRestDay, isRestDay(tomorrow[0], tomorrow[1], tomorrow[2], inIsrael));
    }

    function isRestDay(gregorianYear as Number, gregorianMonth as Number, gregorianDay as Number, inIsrael as Boolean) as Boolean {
        var date = HebrewDate.fromGregorian(gregorianYear, gregorianMonth, gregorianDay);
        var calendar = DayFlags.forDate(date[0] as Number, date[1] as Number, date[2] as Number, inIsrael);
        return (calendar & (DayFlags.SHABBAT | DayFlags.YOM_TOV)) != 0;
    }

    function motzeiFlag(wasRestDay as Boolean, nextIsRestDay as Boolean) as Number {
        return wasRestDay && !nextIsRestDay ? PrayerFlags.MOTZEI_SHABBAT_YOM_TOV : 0;
    }

    function weekdayFlags(weekday as Number) as Number {
        return weekday < HebrewDate.SATURDAY ? PrayerFlags.SUNDAY << weekday : 0;
    }

    function seasonFlags(month as Number, day as Number, gregorianYear as Number, gregorianMonth as Number, gregorianDay as Number, inIsrael as Boolean) as Number {
        var dew = PrayerSeason.moridHatal(month, day) ? PrayerFlags.MORID_HATAL : 0;
        var rain = PrayerSeason.requestsRain(month, day, gregorianYear, gregorianMonth, gregorianDay, inIsrael) ? PrayerFlags.REQUEST_RAIN : 0;
        return dew | rain;
    }

    function festivalFlags(calendar as Number, month as Number, day as Number, inJerusalem as Boolean) as Number {
        return carry(calendar, DayFlags.ROSH_CHODESH, PrayerFlags.ROSH_CHODESH)
            | carry(calendar, DayFlags.CHANUKAH, PrayerFlags.CHANUKAH)
            | carry(calendar, DayFlags.ASERET_YEMEI_TESHUVA, PrayerFlags.ASERET_YEMEI_TESHUVA)
            | carry(calendar, DayFlags.NO_TACHANUN, PrayerFlags.NO_TACHANUN)
            | israelDayFlags(calendar)
            | carry(calendar, DayFlags.YOM_HASHOAH, PrayerFlags.YOM_HASHOAH)
            | purimFlag(calendar, inJerusalem)
            | cholHamoedFlag(calendar, month)
            | sukkotDayFlags(calendar, month, day)
            | tishreiFlags(month, day);
    }

    function israelDayFlags(calendar as Number) as Number {
        return carry(calendar, ISRAEL_DAYS, PrayerFlags.ISRAEL_DAY | PrayerFlags.ISRAEL_DAY_HALLEL);
    }

    function purimFlag(calendar as Number, inJerusalem as Boolean) as Number {
        var observed = DayFlags.PURIM | (inJerusalem ? DayFlags.SHUSHAN_PURIM : 0);
        return carry(calendar, observed, PrayerFlags.PURIM);
    }

    function cholHamoedFlag(calendar as Number, month as Number) as Number {
        var flag = month == HebrewMonths.NISAN ? PrayerFlags.CHOL_HAMOED_PESACH : PrayerFlags.CHOL_HAMOED_SUKKOT;
        return carry(calendar, DayFlags.CHOL_HAMOED, flag);
    }

    function leapYearFlag(hebrewYear as Number) as Number {
        return HebrewDate.isLeapYear(hebrewYear) ? PrayerFlags.LEAP_YEAR : 0;
    }

    function sukkotDayFlags(calendar as Number, month as Number, day as Number) as Number {
        if (month != HebrewMonths.TISHREI || (calendar & DayFlags.CHOL_HAMOED) == 0) {
            return 0;
        }
        var counted = day - FIRST_COUNTED_SUKKOT_DAY_OF_MONTH;
        return ((counted & 1) != 0 ? PrayerFlags.SUKKOT_DAY_BIT_1 : 0)
            | ((counted & 2) != 0 ? PrayerFlags.SUKKOT_DAY_BIT_2 : 0)
            | ((counted & 4) != 0 ? PrayerFlags.SUKKOT_DAY_BIT_4 : 0);
    }

    function tishreiFlags(month as Number, day as Number) as Number {
        if (month != HebrewMonths.TISHREI) {
            return 0;
        }
        return day == DAY_AFTER_KIPPUR ? PrayerFlags.DAY_AFTER_YOM_KIPPUR : 0;
    }

    function fastFlags(calendar as Number, month as Number, day as Number) as Number {
        if ((calendar & DayFlags.PUBLIC_FAST) == 0) {
            return 0;
        }
        return PrayerFlags.PUBLIC_FAST | namedFastFlag(month);
    }

    function namedFastFlag(month as Number) as Number {
        switch (month) {
            case HebrewMonths.TISHREI:
            case HebrewMonths.TEVET:
                return PrayerFlags.FAST_GEDALIAH_OR_TEVET;
            case HebrewMonths.ADAR:
            case HebrewMonths.ADAR_II:
                return PrayerFlags.FAST_ESTHER;
            case HebrewMonths.TAMMUZ:
                return PrayerFlags.SEVENTEEN_TAMMUZ;
            case HebrewMonths.AV:
                return PrayerFlags.NINTH_OF_AV;
        }
        return 0;
    }

    function carry(calendar as Number, calendarBits as Number, prayerBit as Number) as Number {
        return (calendar & calendarBits) != 0 ? prayerBit : 0;
    }
}
