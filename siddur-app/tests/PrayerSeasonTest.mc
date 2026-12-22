import Toybox.Lang;
import Toybox.Test;

(:test)
function moridHatalRunsFromThePesachWeekThroughSheminiAtzeret(logger as Test.Logger) as Boolean {
    Test.assertMessage(!PrayerSeason.moridHatal(1, 15), "15 Nisan");
    Test.assertMessage(PrayerSeason.moridHatal(1, 16), "16 Nisan");
    Test.assertMessage(PrayerSeason.moridHatal(2, 1), "1 Iyar");
    Test.assertMessage(PrayerSeason.moridHatal(6, 29), "29 Elul");
    Test.assertMessage(PrayerSeason.moridHatal(7, 22), "22 Tishrei");
    Test.assertMessage(!PrayerSeason.moridHatal(7, 23), "23 Tishrei");
    Test.assertMessage(!PrayerSeason.moridHatal(8, 10), "10 Cheshvan");
    Test.assertMessage(!PrayerSeason.moridHatal(12, 29), "29 Adar");
    return true;
}

(:test)
function rainIsRequestedInIsraelFromSevenCheshvanUntilPesach(logger as Test.Logger) as Boolean {
    Test.assertMessage(!PrayerSeason.requestsRain(8, 6, 2026, 10, 18, true), "6 Cheshvan");
    Test.assertMessage(PrayerSeason.requestsRain(8, 7, 2026, 10, 19, true), "7 Cheshvan");
    Test.assertMessage(PrayerSeason.requestsRain(9, 1, 2026, 11, 11, true), "1 Kislev");
    Test.assertMessage(PrayerSeason.requestsRain(12, 29, 2027, 3, 8, true), "29 Adar");
    Test.assertMessage(PrayerSeason.requestsRain(13, 1, 2027, 2, 8, true), "1 Adar II");
    Test.assertMessage(PrayerSeason.requestsRain(1, 14, 2027, 4, 21, true), "14 Nisan");
    Test.assertMessage(!PrayerSeason.requestsRain(1, 15, 2027, 4, 22, true), "15 Nisan");
    Test.assertMessage(!PrayerSeason.requestsRain(6, 29, 2027, 9, 1, true), "29 Elul");
    Test.assertMessage(!PrayerSeason.requestsRain(7, 10, 2026, 9, 21, true), "10 Tishrei");
    return true;
}

(:test)
function rainIsRequestedAbroadFromDecemberFourthUntilPesach(logger as Test.Logger) as Boolean {
    Test.assertMessage(!PrayerSeason.requestsRain(9, 2, 2026, 12, 3, false), "3 December");
    Test.assertMessage(PrayerSeason.requestsRain(9, 2, 2026, 12, 4, false), "4 December");
    Test.assertMessage(!PrayerSeason.requestsRain(9, 5, 2031, 12, 4, false), "4 December before a leap year");
    Test.assertMessage(PrayerSeason.requestsRain(9, 6, 2031, 12, 5, false), "5 December before a leap year");
    Test.assertMessage(PrayerSeason.requestsRain(10, 1, 2026, 12, 12, false), "1 Tevet");
    Test.assertMessage(PrayerSeason.requestsRain(1, 14, 2027, 4, 21, false), "14 Nisan");
    Test.assertMessage(!PrayerSeason.requestsRain(1, 16, 2027, 4, 23, false), "16 Nisan");
    Test.assertMessage(!PrayerSeason.requestsRain(2, 1, 2027, 4, 29, false), "1 Iyar in April");
    Test.assertMessage(!PrayerSeason.requestsRain(8, 20, 2026, 11, 1, false), "20 Cheshvan");
    return true;
}
