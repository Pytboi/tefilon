import Toybox.Lang;

module DayFlags {
    const ROSH_CHODESH = 1;
    const SHABBAT = 2;
    const YOM_TOV = 4;
    const CHOL_HAMOED = 8;
    const CHANUKAH = 16;
    const PURIM = 32;
    const SHUSHAN_PURIM = 64;
    const PUBLIC_FAST = 128;
    const ASERET_YEMEI_TESHUVA = 256;
    const NO_TACHANUN = 512;
    const YOM_HASHOAH = 1024;
    const YOM_HAZIKARON = 2048;
    const YOM_HAATZMAUT = 4096;
    const YOM_YERUSHALAYIM = 8192;
    const WITHOUT_TACHANUN_WHEN_PRESENT = ROSH_CHODESH | SHABBAT | YOM_TOV | CHOL_HAMOED | CHANUKAH | YOM_HAATZMAUT | YOM_YERUSHALAYIM;
    const LAST_DAY_OF_ASERET_YEMEI_TESHUVA = 10;
    const LAST_DAY_OF_KISLEV_BEFORE_CHANUKAH = 24;
    const CHANUKAH_LENGTH = 8;

    function forDate(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number, inIsrael as Boolean) as Number {
        var flags = calendarPositionFlags(hebrewYear, hebrewMonth, hebrewDay);
        flags |= festivalFlags(hebrewYear, hebrewMonth, hebrewDay, inIsrael);
        flags |= purimAndFastFlags(hebrewYear, hebrewMonth, hebrewDay);
        flags |= ModernHolidays.flagsFor(hebrewYear, hebrewMonth, hebrewDay);
        var omitsTachanun = (flags & WITHOUT_TACHANUN_WHEN_PRESENT) != 0 || NoTachanunDays.isOnCalendarDate(hebrewMonth, hebrewDay);
        return omitsTachanun ? flags | NO_TACHANUN : flags;
    }

    function calendarPositionFlags(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Number {
        var isShabbat = HebrewDate.weekday(hebrewYear, hebrewMonth, hebrewDay) == HebrewDate.SATURDAY;
        var isAseretYemeiTeshuva = hebrewMonth == HebrewMonths.TISHREI && hebrewDay <= LAST_DAY_OF_ASERET_YEMEI_TESHUVA;
        return bitWhen(RoshChodesh.includes(hebrewMonth, hebrewDay), ROSH_CHODESH)
            | bitWhen(isShabbat, SHABBAT)
            | bitWhen(isAseretYemeiTeshuva, ASERET_YEMEI_TESHUVA);
    }

    function bitWhen(condition as Boolean, bit as Number) as Number {
        return condition ? bit : 0;
    }

    function festivalFlags(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number, inIsrael as Boolean) as Number {
        return bitWhen(YomTovDays.isYomTov(hebrewMonth, hebrewDay, inIsrael), YOM_TOV)
            | bitWhen(YomTovDays.isCholHamoed(hebrewMonth, hebrewDay, inIsrael), CHOL_HAMOED)
            | bitWhen(chanukahDay(hebrewYear, hebrewMonth, hebrewDay) > 0, CHANUKAH);
    }

    function purimAndFastFlags(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Number {
        return bitWhen(PurimDays.isPurim(hebrewYear, hebrewMonth, hebrewDay), PURIM)
            | bitWhen(PurimDays.isShushanPurim(hebrewYear, hebrewMonth, hebrewDay), SHUSHAN_PURIM)
            | bitWhen(FastDays.isFastDay(hebrewYear, hebrewMonth, hebrewDay), PUBLIC_FAST);
    }

    function omerDay(hebrewMonth as Number, hebrewDay as Number) as Number {
        switch (hebrewMonth) {
            case HebrewMonths.NISAN:
                return hebrewDay >= 16 ? hebrewDay - 15 : 0;
            case HebrewMonths.IYAR:
                return hebrewDay + 15;
            case HebrewMonths.SIVAN:
                return hebrewDay <= 5 ? hebrewDay + 44 : 0;
        }
        return 0;
    }

    function chanukahDay(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Number {
        if (hebrewMonth == HebrewMonths.KISLEV) {
            return hebrewDay > LAST_DAY_OF_KISLEV_BEFORE_CHANUKAH ? hebrewDay - LAST_DAY_OF_KISLEV_BEFORE_CHANUKAH : 0;
        }
        if (hebrewMonth != HebrewMonths.TEVET) {
            return 0;
        }
        var kislevLength = HebrewDate.daysInMonth(hebrewYear, HebrewMonths.KISLEV);
        var chanukahNumber = kislevLength - LAST_DAY_OF_KISLEV_BEFORE_CHANUKAH + hebrewDay;
        return chanukahNumber <= CHANUKAH_LENGTH ? chanukahNumber : 0;
    }
    function holidayName(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number, inIsrael as Boolean) as String or Null {
        if (FastDays.isFastDay(hebrewYear, hebrewMonth, hebrewDay)) {
            return HolidayNames.ofFast(hebrewMonth);
        }
        var name = HolidayNames.ofFestival(hebrewYear, hebrewMonth, hebrewDay, inIsrael);
        if (name == null && RoshChodesh.includes(hebrewMonth, hebrewDay)) {
            return HolidayNames.ROSH_CHODESH;
        }
        return name;
    }
}
