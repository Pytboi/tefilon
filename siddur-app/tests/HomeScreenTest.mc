import Toybox.Lang;
import Toybox.Test;

// In the order of the constants of Zmanim: netz, shkia, shema, tefilla, chatzot, mincha gedola, plag, alot, tzeit.
const TIMES_OF_A_DAY = [360.0, 1080.0, 540.0, 600.0, 720.0, 750.0, 1005.0, 288.0, 1094.0];

(:test)
function theSuggestedPrayerFollowsTheTimeOfDay(logger as Test.Logger) as Boolean {
    Test.assertEqualMessage(HomeMenu.prayerAt(30, TIMES_OF_A_DAY), HomeMenu.ARVIT, "after midnight");
    Test.assertEqualMessage(HomeMenu.prayerAt(300, TIMES_OF_A_DAY), HomeMenu.SHACHARIT, "after dawn");
    Test.assertEqualMessage(HomeMenu.prayerAt(730, TIMES_OF_A_DAY), HomeMenu.MINCHA, "after midday");
    Test.assertEqualMessage(HomeMenu.prayerAt(1080, TIMES_OF_A_DAY), HomeMenu.ARVIT, "from sunset");
    return true;
}

(:test)
function musafIsOfferedOnlyOnADayThatHasIt(logger as Test.Logger) as Boolean {
    var plain = HomeMenu.entries(HomeMenu.MINCHA, PrayerFlags.SUNDAY);
    var newMonth = HomeMenu.entries(HomeMenu.MINCHA, PrayerFlags.SUNDAY | PrayerFlags.ROSH_CHODESH);
    Test.assertEqualMessage(plain[0], HomeMenu.MINCHA, "the suggested prayer is first");
    Test.assertEqualMessage(plain.indexOf(HomeMenu.MUSAF), -1, "an ordinary day");
    Test.assertEqualMessage(plain.size(), HomeMenu.TITLES.size() - 1, "all the rest, once each");
    Test.assertMessage(!HomeMenu.hasMusaf(PrayerFlags.TUESDAY | PrayerFlags.CHANUKAH | PrayerFlags.NO_TACHANUN), "Chanukah has no musaf");
    Test.assertMessage(HomeMenu.hasMusaf(PrayerFlags.CHOL_HAMOED_SUKKOT), "Chol Hamoed has musaf");
    Test.assertEqualMessage(newMonth.size(), HomeMenu.TITLES.size(), "Rosh Chodesh");
    return true;
}

(:test)
function theNextZmanIsTheFirstThatHasNotPassed(logger as Test.Logger) as Boolean {
    Test.assertEqualMessage(ZmanimScreen.nextPosition(0, TIMES_OF_A_DAY), 0, "dawn");
    Test.assertEqualMessage(ZmanimScreen.nextPosition(1080, TIMES_OF_A_DAY), 8, "nightfall comes after sunset");
    Test.assertEqualMessage(ZmanimScreen.nextPosition(1100, TIMES_OF_A_DAY), -1, "none is left today");
    return true;
}

(:test)
function theOmerNightIsTheOneThatStartsInTheEvening(logger as Test.Logger) as Boolean {
    Test.assertEqualMessage(PrayerDay.omerNightAfter([2027, 4, 22]), 1, "the end of 15 Nisan 5787");
    Test.assertEqualMessage(PrayerDay.omerNightAfter([2027, 4, 21]), 0, "the evening of the seder");
    Test.assertEqualMessage(PrayerDay.omerNightAfter([2027, 6, 9]), 49, "the last night");
    Test.assertEqualMessage(PrayerDay.omerNightAfter([2027, 6, 10]), 0, "the evening of Shavuot");
    return true;
}
