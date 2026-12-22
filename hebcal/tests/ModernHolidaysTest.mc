import Toybox.Lang;
import Toybox.Test;

(:test)
function observedDaysOfTheModernHolidaysMatchTheRecordedYears(logger as Test.Logger) as Boolean {
    var rows = ModernHolidayFixture.rows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i] as Array;
        var year = row[0] as Number;
        Test.assertEqualMessage(ModernHolidays.yomHashoahDay(year), row[1], "Yom HaShoah " + year);
        Test.assertEqualMessage(ModernHolidays.yomHazikaronDay(year), row[2], "Yom HaZikaron " + year);
        Test.assertEqualMessage(ModernHolidays.yomHaatzmautDay(year), row[3], "Yom HaAtzmaut " + year);
        Test.assertEqualMessage(ModernHolidays.YOM_YERUSHALAYIM_DAY, row[4], "Yom Yerushalayim " + year);
    }
    return true;
}
