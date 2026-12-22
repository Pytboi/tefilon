import Toybox.Lang;
import Toybox.Test;

const IN_ISRAEL = true;
const ABROAD = false;
const IN_JERUSALEM = true;
const OUTSIDE_JERUSALEM = false;

(:test)
function anOrdinaryWinterMondayHasOnlyItsWeekdayAndTheRainRequest(logger as Test.Logger) as Boolean {
    var expected = PrayerFlags.MONDAY | PrayerFlags.REQUEST_RAIN | PrayerFlags.LEAP_YEAR;
    Test.assertEqualMessage(PrayerCalendar.flagsFor(2026, 12, 21, IN_ISRAEL, OUTSIDE_JERUSALEM), expected, "11 Tevet 5787");
    return true;
}

(:test)
function chanukahDaysOmitTachanunAndKeepTheRainRequest(logger as Test.Logger) as Boolean {
    var expected = PrayerFlags.MONDAY | PrayerFlags.REQUEST_RAIN | PrayerFlags.CHANUKAH | PrayerFlags.NO_TACHANUN | PrayerFlags.LEAP_YEAR;
    Test.assertEqualMessage(PrayerCalendar.flagsFor(2026, 12, 7, IN_ISRAEL, OUTSIDE_JERUSALEM), expected, "3 Chanukah 5787");
    return true;
}

(:test)
function fastOfGedaliahFallsInTheTenDaysOfRepentanceWithDew(logger as Test.Logger) as Boolean {
    var expected = PrayerFlags.MONDAY | PrayerFlags.MORID_HATAL | PrayerFlags.ASERET_YEMEI_TESHUVA
        | PrayerFlags.PUBLIC_FAST | PrayerFlags.FAST_GEDALIAH_OR_TEVET | PrayerFlags.LEAP_YEAR;
    Test.assertEqualMessage(PrayerCalendar.flagsFor(2026, 9, 14, IN_ISRAEL, OUTSIDE_JERUSALEM), expected, "3 Tishrei 5787");
    return true;
}

(:test)
function purimCountsOnTheFifteenthOnlyInJerusalem(logger as Test.Logger) as Boolean {
    var common = PrayerFlags.REQUEST_RAIN | PrayerFlags.NO_TACHANUN | PrayerFlags.LEAP_YEAR;
    Test.assertEqualMessage(PrayerCalendar.flagsFor(2027, 3, 23, IN_ISRAEL, OUTSIDE_JERUSALEM), common | PrayerFlags.TUESDAY | PrayerFlags.PURIM, "14 Adar 5787");
    Test.assertEqualMessage(PrayerCalendar.flagsFor(2027, 3, 24, IN_ISRAEL, OUTSIDE_JERUSALEM), common | PrayerFlags.WEDNESDAY, "15 Adar outside Jerusalem");
    Test.assertEqualMessage(PrayerCalendar.flagsFor(2027, 3, 24, IN_ISRAEL, IN_JERUSALEM), common | PrayerFlags.WEDNESDAY | PrayerFlags.PURIM, "15 Adar in Jerusalem");
    return true;
}

(:test)
function cholHamoedPesachInIsraelHasDewNoRainRequestAndNoTachanun(logger as Test.Logger) as Boolean {
    var expected = PrayerFlags.FRIDAY | PrayerFlags.MORID_HATAL | PrayerFlags.CHOL_HAMOED_PESACH | PrayerFlags.NO_TACHANUN | PrayerFlags.LEAP_YEAR;
    Test.assertEqualMessage(PrayerCalendar.flagsFor(2027, 4, 23, IN_ISRAEL, OUTSIDE_JERUSALEM), expected, "16 Nisan 5787");
    return true;
}

(:test)
function shabbatIsMarkedAsShabbat(logger as Test.Logger) as Boolean {
    Test.assertMessage(PrayerCalendar.isRestDay(2026, 12, 19, IN_ISRAEL), "9 Tevet 5787 is a Saturday");
    return true;
}

(:test)
function theEveningAfterShabbatBelongsToTheTenthOfTevetAndIsMotzeiShabbat(logger as Test.Logger) as Boolean {
    var expected = PrayerFlags.SUNDAY | PrayerFlags.REQUEST_RAIN | PrayerFlags.MOTZEI_SHABBAT_YOM_TOV
        | PrayerFlags.PUBLIC_FAST | PrayerFlags.FAST_GEDALIAH_OR_TEVET | PrayerFlags.LEAP_YEAR;
    Test.assertEqualMessage(PrayerCalendar.eveningFlagsFor(2026, 12, 19, IN_ISRAEL, OUTSIDE_JERUSALEM), expected, "Saturday evening before the fast of 10 Tevet");
    return true;
}

(:test)
function theEveningOfAnOrdinaryMondayBelongsToTuesday(logger as Test.Logger) as Boolean {
    var expected = PrayerFlags.TUESDAY | PrayerFlags.REQUEST_RAIN | PrayerFlags.LEAP_YEAR;
    Test.assertEqualMessage(PrayerCalendar.eveningFlagsFor(2026, 12, 21, IN_ISRAEL, OUTSIDE_JERUSALEM), expected, "Monday evening");
    return true;
}

(:test)
function theEveningBeforeShabbatIsNotMotzeiShabbat(logger as Test.Logger) as Boolean {
    var flags = PrayerCalendar.eveningFlagsFor(2026, 12, 17, IN_ISRAEL, OUTSIDE_JERUSALEM);
    Test.assertMessage((flags & PrayerFlags.MOTZEI_SHABBAT_YOM_TOV) == 0, "Thursday evening");
    Test.assertMessage((flags & PrayerFlags.FRIDAY) != 0, "belongs to Friday");
    return true;
}

const SUKKOT_DAY_BITS = PrayerFlags.SUKKOT_DAY_BIT_1 | PrayerFlags.SUKKOT_DAY_BIT_2 | PrayerFlags.SUKKOT_DAY_BIT_4;

(:test)
function theFirstCholHamoedDayOfSukkotInIsraelCarriesNoDayBits(logger as Test.Logger) as Boolean {
    var flags = PrayerCalendar.flagsFor(2026, 9, 27, IN_ISRAEL, OUTSIDE_JERUSALEM);
    Test.assertMessage((flags & PrayerFlags.CHOL_HAMOED_SUKKOT) != 0, "16 Tishrei in Israel is Chol Hamoed");
    Test.assertEqualMessage(flags & SUKKOT_DAY_BITS, 0, "the second day of Sukkot");
    return true;
}

(:test)
function theSeventeenthOfTishreiIsTheThirdDayOfSukkot(logger as Test.Logger) as Boolean {
    var flags = PrayerCalendar.flagsFor(2026, 9, 28, IN_ISRAEL, OUTSIDE_JERUSALEM);
    Test.assertEqualMessage(flags & SUKKOT_DAY_BITS, PrayerFlags.SUKKOT_DAY_BIT_1, "17 Tishrei");
    return true;
}

(:test)
function hoshanaRabbaIsTheSeventhDayOfSukkot(logger as Test.Logger) as Boolean {
    var flags = PrayerCalendar.flagsFor(2026, 10, 2, IN_ISRAEL, OUTSIDE_JERUSALEM);
    Test.assertEqualMessage(flags & SUKKOT_DAY_BITS, PrayerFlags.SUKKOT_DAY_BIT_1 | PrayerFlags.SUKKOT_DAY_BIT_4, "21 Tishrei");
    return true;
}

(:test)
function outsideIsraelTheSixteenthIsYomTovAndHasNoSukkotDayBits(logger as Test.Logger) as Boolean {
    var flags = PrayerCalendar.flagsFor(2026, 9, 27, ABROAD, OUTSIDE_JERUSALEM);
    Test.assertMessage(PrayerCalendar.isRestDay(2026, 9, 27, ABROAD), "16 Tishrei abroad");
    Test.assertEqualMessage(flags & SUKKOT_DAY_BITS, 0, "no counted day");
    return true;
}

(:test)
function outsideIsraelTheSeventeenthIsStillTheThirdDayOfSukkot(logger as Test.Logger) as Boolean {
    var flags = PrayerCalendar.flagsFor(2026, 9, 28, ABROAD, OUTSIDE_JERUSALEM);
    Test.assertEqualMessage(flags & SUKKOT_DAY_BITS, PrayerFlags.SUKKOT_DAY_BIT_1, "17 Tishrei abroad");
    return true;
}

(:test)
function aDayOutsideSukkotCarriesNoSukkotDayBits(logger as Test.Logger) as Boolean {
    var flags = PrayerCalendar.flagsFor(2026, 12, 21, IN_ISRAEL, OUTSIDE_JERUSALEM);
    Test.assertEqualMessage(flags & SUKKOT_DAY_BITS, 0, "11 Tevet");
    return true;
}

(:test)
function everyDayOfALeapYearIsMarkedAndOtherYearsAreNot(logger as Test.Logger) as Boolean {
    Test.assertMessage((PrayerCalendar.flagsFor(2026, 12, 21, IN_ISRAEL, OUTSIDE_JERUSALEM) & PrayerFlags.LEAP_YEAR) != 0, "5787 is a leap year");
    Test.assertMessage((PrayerCalendar.flagsFor(2027, 12, 1, IN_ISRAEL, OUTSIDE_JERUSALEM) & PrayerFlags.LEAP_YEAR) == 0, "5788 is not");
    return true;
}

(:test)
function independenceDayIsAnIsraelDayWithHallelAndNoTachanun(logger as Test.Logger) as Boolean {
    var expected = PrayerFlags.WEDNESDAY | PrayerFlags.MORID_HATAL | PrayerFlags.NO_TACHANUN | PrayerFlags.ISRAEL_DAY | PrayerFlags.ISRAEL_DAY_HALLEL | PrayerFlags.LEAP_YEAR;
    Test.assertEqualMessage(PrayerCalendar.flagsFor(2027, 5, 12, IN_ISRAEL, OUTSIDE_JERUSALEM), expected, "5 Iyar 5787");
    return true;
}

(:test)
function jerusalemDayIsAnIsraelDayWithHallelAndNoTachanun(logger as Test.Logger) as Boolean {
    var expected = PrayerFlags.FRIDAY | PrayerFlags.MORID_HATAL | PrayerFlags.NO_TACHANUN | PrayerFlags.ISRAEL_DAY | PrayerFlags.ISRAEL_DAY_HALLEL | PrayerFlags.LEAP_YEAR;
    Test.assertEqualMessage(PrayerCalendar.flagsFor(2027, 6, 4, IN_ISRAEL, OUTSIDE_JERUSALEM), expected, "28 Iyar 5787");
    return true;
}

(:test)
function yomHashoahIsMarkedWithoutHallel(logger as Test.Logger) as Boolean {
    var flags = PrayerCalendar.flagsFor(2027, 5, 4, IN_ISRAEL, OUTSIDE_JERUSALEM);
    Test.assertMessage((flags & PrayerFlags.YOM_HASHOAH) != 0, "27 Nisan 5787");
    Test.assertMessage((flags & (PrayerFlags.ISRAEL_DAY | PrayerFlags.ISRAEL_DAY_HALLEL)) == 0, "27 Nisan is not an Israel day");
    return true;
}

(:test)
function theHallelSettingRemovesTheHallelOfIsraelDaysOnly(logger as Test.Logger) as Boolean {
    var israelDay = PrayerFlags.ISRAEL_DAY | PrayerFlags.ISRAEL_DAY_HALLEL | PrayerFlags.WEDNESDAY;
    Test.assertEqualMessage(PrayerDay.withSettings(israelDay, false, false), PrayerFlags.ISRAEL_DAY | PrayerFlags.WEDNESDAY, "setting off");
    Test.assertEqualMessage(PrayerDay.withSettings(israelDay, false, true), israelDay, "setting on");
    Test.assertEqualMessage(PrayerDay.withSettings(PrayerFlags.WEDNESDAY, true, true), PrayerFlags.WEDNESDAY | PrayerFlags.MOURNER_HOUSE, "mourner house");
    return true;
}

(:test)
function theNinthOfAvHasItsOwnFlag(logger as Test.Logger) as Boolean {
    var flags = PrayerCalendar.flagsFor(2027, 8, 12, IN_ISRAEL, OUTSIDE_JERUSALEM);
    Test.assertMessage((flags & PrayerFlags.PUBLIC_FAST) != 0, "9 Av 5787 is a fast");
    Test.assertMessage((flags & PrayerFlags.NINTH_OF_AV) != 0, "9 Av 5787");
    return true;
}

(:test)
function aFastInTheCalendarNeedsNoSettingAndTheSettingAddsAFastToAnyDay(logger as Test.Logger) as Boolean {
    var fastDay = PrayerFlags.SUNDAY | PrayerFlags.PUBLIC_FAST | PrayerFlags.FAST_GEDALIAH_OR_TEVET;
    Test.assertEqualMessage(PrayerDay.withPublicFast(fastDay, false), fastDay, "a calendar fast with the setting off");
    Test.assertEqualMessage(PrayerDay.withPublicFast(PrayerFlags.SUNDAY, true), PrayerFlags.SUNDAY | PrayerFlags.PUBLIC_FAST, "setting on");
    Test.assertEqualMessage(PrayerDay.withPublicFast(PrayerFlags.SUNDAY, false), PrayerFlags.SUNDAY, "an ordinary day");
    return true;
}

(:test)
function thePrayingAloneSettingAddsOnlyItsOwnFlag(logger as Test.Logger) as Boolean {
    Test.assertEqualMessage(PrayerDay.withPrayingAlone(PrayerFlags.SUNDAY, true), PrayerFlags.SUNDAY | PrayerFlags.PRAYING_ALONE, "alone");
    Test.assertEqualMessage(PrayerDay.withPrayingAlone(PrayerFlags.SUNDAY, false), PrayerFlags.SUNDAY, "with a congregation");
    return true;
}
