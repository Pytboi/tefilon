import Toybox.Lang;
import Toybox.Test;

(:test)
function monthNameMatchesRecordedHebrewMonthNames(logger as Test.Logger) as Boolean {
    var rows = MonthNameFixture.rows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        var actual = MonthNames.of(row[0] as Number, row[1] as Number);
        Test.assertEqualMessage(actual, row[2], "month name " + row[0] + "-" + row[1]);
    }
    return true;
}
