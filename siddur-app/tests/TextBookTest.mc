import Toybox.Lang;
import Toybox.Test;

const ALL_SHACHARIT_HEADINGS = 25;
const ALL_DAYS_WITHOUT_TACHANUN = PrayerFlags.NO_TACHANUN;

function shacharitFor(flags as Number) as TextBook {
    var headings = [Shac.headingLines(), Shac.headingTitles(), Shac.headingConditions()];
    return new TextBook("shac", Shac.chunkIds(), Shac.lineCount(), Shac.chunkSize(), headings, flags);
}

function musafFor(flags as Number) as TextBook {
    var headings = [Mus.headingLines(), Mus.headingTitles(), Mus.headingConditions()];
    return new TextBook("mus", Mus.chunkIds(), Mus.lineCount(), Mus.chunkSize(), headings, flags);
}

(:test)
function anOrdinarySundayHasNeitherHallelNorTheTorahReadingNorThePartAfterTheAmida(logger as Test.Logger) as Boolean {
    var book = shacharitFor(PrayerFlags.SUNDAY);
    Test.assertEqualMessage(book.headingTitles.size(), ALL_SHACHARIT_HEADINGS - 6, "Sunday");
    return true;
}

(:test)
function anOrdinaryMondayAddsTheTorahReading(logger as Test.Logger) as Boolean {
    var book = shacharitFor(PrayerFlags.MONDAY | PrayerFlags.MONDAY_THURSDAY);
    Test.assertEqualMessage(book.headingTitles.size(), ALL_SHACHARIT_HEADINGS - 5, "Monday");
    return true;
}

(:test)
function roshChodeshOnAWednesdayHasHallelButNoVidui(logger as Test.Logger) as Boolean {
    var book = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.ROSH_CHODESH | ALL_DAYS_WITHOUT_TACHANUN);
    Test.assertEqualMessage(book.headingTitles.size(), ALL_SHACHARIT_HEADINGS - 6, "Rosh Chodesh without the vidui, kaveh and alenu");
    return true;
}

(:test)
function cholHamoedSukkotAlsoLeavesTheSongOfTheDayForAfterMusaf(logger as Test.Logger) as Boolean {
    var book = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.CHOL_HAMOED_SUKKOT | ALL_DAYS_WITHOUT_TACHANUN);
    Test.assertEqualMessage(book.headingTitles.size(), ALL_SHACHARIT_HEADINGS - 7, "Chol Hamoed");
    return true;
}

(:test)
function chanukahHasHallelAndKeepsTheClosingPrayersInShacharit(logger as Test.Logger) as Boolean {
    var book = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.CHANUKAH | ALL_DAYS_WITHOUT_TACHANUN);
    Test.assertEqualMessage(book.headingTitles.size(), ALL_SHACHARIT_HEADINGS - 4, "Chanukah without the vidui, the state prayer and Yom Hashoah");
    return true;
}

(:test)
function onAnOrdinaryDayTheMusafBookOnlySaysThereIsNoMusaf(logger as Test.Logger) as Boolean {
    var book = musafFor(PrayerFlags.SUNDAY);
    Test.assertEqualMessage(book.headingTitles.size(), 1, "Sunday");
    return true;
}

(:test)
function roshChodeshMusafHasItsAmidaThePsalmAndTheClosingPrayers(logger as Test.Logger) as Boolean {
    var book = musafFor(PrayerFlags.WEDNESDAY | PrayerFlags.ROSH_CHODESH | ALL_DAYS_WITHOUT_TACHANUN);
    Test.assertEqualMessage(book.headingTitles.size(), 6, "Rosh Chodesh");
    return true;
}

(:test)
function cholHamoedMusafHasItsAmidaTheSongOfTheDayAndTheClosingPrayers(logger as Test.Logger) as Boolean {
    var pesach = musafFor(PrayerFlags.WEDNESDAY | PrayerFlags.CHOL_HAMOED_PESACH | ALL_DAYS_WITHOUT_TACHANUN);
    var sukkot = musafFor(PrayerFlags.WEDNESDAY | PrayerFlags.CHOL_HAMOED_SUKKOT | ALL_DAYS_WITHOUT_TACHANUN);
    Test.assertEqualMessage(pesach.headingTitles.size(), 5, "Pesach");
    Test.assertEqualMessage(sukkot.headingTitles.size(), 5, "Sukkot");
    return true;
}

(:test)
function independenceDayAddsHallelAndThePrayerForTheStateToShacharit(logger as Test.Logger) as Boolean {
    var plain = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.NO_TACHANUN | PrayerFlags.MORID_HATAL);
    var celebrated = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.NO_TACHANUN | PrayerFlags.MORID_HATAL | PrayerFlags.ISRAEL_DAY | PrayerFlags.ISRAEL_DAY_HALLEL);
    Test.assertEqualMessage(celebrated.headingTitles.size(), plain.headingTitles.size() + 2, "Hallel and the state prayer");
    return true;
}

(:test)
function independenceDayWithoutTheHallelSettingKeepsOnlyThePrayerForTheState(logger as Test.Logger) as Boolean {
    var plain = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.NO_TACHANUN);
    var withoutHallel = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.NO_TACHANUN | PrayerFlags.ISRAEL_DAY);
    Test.assertEqualMessage(withoutHallel.headingTitles.size(), plain.headingTitles.size() + 1, "state prayer only");
    return true;
}

(:test)
function yomHashoahAddsItsOwnSectionToShacharit(logger as Test.Logger) as Boolean {
    var plain = shacharitFor(PrayerFlags.TUESDAY | PrayerFlags.NO_TACHANUN);
    var remembered = shacharitFor(PrayerFlags.TUESDAY | PrayerFlags.NO_TACHANUN | PrayerFlags.YOM_HASHOAH);
    Test.assertEqualMessage(remembered.headingTitles.size(), plain.headingTitles.size() + 1, "Yom Hashoah");
    return true;
}

(:test)
function aPublicFastAddsItsTorahReadingAndAvinuMalkeinuToShacharit(logger as Test.Logger) as Boolean {
    var plain = shacharitFor(PrayerFlags.TUESDAY);
    var fast = shacharitFor(PrayerFlags.TUESDAY | PrayerFlags.PUBLIC_FAST | PrayerFlags.FAST_ESTHER);
    Test.assertEqualMessage(fast.headingTitles.size(), plain.headingTitles.size() + 3, "Torah reading prayers, fast torah reading and the part after the amida");
    return true;
}
