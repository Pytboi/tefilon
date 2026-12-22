import Toybox.Lang;
import Toybox.Math;
import Toybox.Test;

const TOLERANCE_MINUTES = 2.5;
const FIRST_COMPARED_COLUMN = 5;
const COMPARED_TIMES = [Zmanim.NETZ, Zmanim.SHKIA, Zmanim.CHATZOT];

(:test)
function sunriseSunsetAndMiddayMatchTheRecordedOnesWithinTwoAndAHalfMinutes(logger as Test.Logger) as Boolean {
    var rows = ZmanimFixture.rows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i] as Array;
        var times = Zmanim.utcMinutes(row[0] as Number, row[1] as Number, row[2] as Number, row[3] as Float, row[4] as Float);
        for (var column = 0; column < COMPARED_TIMES.size(); column++) {
            var expected = row[FIRST_COMPARED_COLUMN + column] as Float;
            var difference = (times[COMPARED_TIMES[column]] as Float) - expected;
            Test.assertMessage(difference.abs() <= TOLERANCE_MINUTES, "row " + i + " column " + column + " differs by " + difference);
        }
    }
    return true;
}

(:test)
function alotIsSeventyTwoMinutesBeforeSunriseAndTzeitFollowsSunset(logger as Test.Logger) as Boolean {
    var times = Zmanim.utcMinutes(2026, 12, 21, 31.778, 35.235);
    var sunrise = times[Zmanim.NETZ] as Float;
    var sunset = times[Zmanim.SHKIA] as Float;
    Test.assertMessage(((sunrise - (times[Zmanim.ALOT] as Float)) - 72.0).abs() < 0.01, "alot");
    var tzeitAfterSunset = (times[Zmanim.TZEIT] as Float) - sunset;
    Test.assertMessage(tzeitAfterSunset > 10.0 && tzeitAfterSunset < 14.0, "tzeit is about thirteen and a half minutes after sunset");
    return true;
}

(:test)
function theSeasonalHoursAreTwelfthsOfTheDayBetweenSunriseAndSunset(logger as Test.Logger) as Boolean {
    var times = Zmanim.utcMinutes(2026, 12, 21, 31.778, 35.235);
    var sunrise = times[Zmanim.NETZ] as Float;
    var hour = ((times[Zmanim.SHKIA] as Float) - sunrise) / 12.0;
    Test.assertMessage(((times[Zmanim.SOF_ZMAN_SHEMA] as Float) - (sunrise + 3.0 * hour)).abs() < 0.01, "latest Shema after three hours");
    Test.assertMessage(((times[Zmanim.SOF_ZMAN_TEFILLA] as Float) - (sunrise + 4.0 * hour)).abs() < 0.01, "latest Tefilla after four hours");
    Test.assertMessage(((times[Zmanim.MINCHA_GEDOLA] as Float) - (sunrise + 6.5 * hour)).abs() < 0.01, "Mincha Gedola after six and a half");
    Test.assertMessage(((times[Zmanim.PLAG] as Float) - ((times[Zmanim.SHKIA] as Float) - 1.25 * hour)).abs() < 0.01, "Plag an hour and a quarter before sunset");
    return true;
}
