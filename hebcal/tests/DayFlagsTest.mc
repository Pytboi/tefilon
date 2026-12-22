import Toybox.Lang;
import Toybox.Test;

function rowLabel(row as Array, what as String) as String {
    return what + " " + row[0] + "-" + row[1] + "-" + row[2] + " israel=" + row[3];
}

function assertSameName(actual as String or Null, expected as Object or Null, label as String) as Void {
    if (expected == null) {
        Test.assertMessage(actual == null, label + " expected no name");
    } else {
        Test.assertEqualMessage(actual, expected, label);
    }
}

(:test)
function forDateMatchesRecordedFlags(logger as Test.Logger) as Boolean {
    var rows = DayFlagsFixture.rows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        var actual = DayFlags.forDate(row[0] as Number, row[1] as Number, row[2] as Number, row[3] as Boolean);
        Test.assertEqualMessage(actual, row[4], rowLabel(row, "flags"));
    }
    return true;
}

(:test)
function omerDayMatchesRecordedOmerCount(logger as Test.Logger) as Boolean {
    var rows = DayFlagsFixture.rows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        Test.assertEqualMessage(DayFlags.omerDay(row[1] as Number, row[2] as Number), row[5], rowLabel(row, "omer"));
    }
    return true;
}

(:test)
function chanukahDayMatchesRecordedCandleCount(logger as Test.Logger) as Boolean {
    var rows = DayFlagsFixture.rows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        var actual = DayFlags.chanukahDay(row[0] as Number, row[1] as Number, row[2] as Number);
        Test.assertEqualMessage(actual, row[6], rowLabel(row, "chanukah"));
    }
    return true;
}

(:test)
function holidayNameMatchesRecordedHebrewNames(logger as Test.Logger) as Boolean {
    var rows = DayFlagsFixture.rows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        var actual = DayFlags.holidayName(row[0] as Number, row[1] as Number, row[2] as Number, row[3] as Boolean);
        assertSameName(actual, row[7], rowLabel(row, "name"));
    }
    return true;
}

(:test)
function everyFlagBitIsDistinct(logger as Test.Logger) as Boolean {
    var bits = [DayFlags.ROSH_CHODESH, DayFlags.SHABBAT, DayFlags.YOM_TOV, DayFlags.CHOL_HAMOED, DayFlags.CHANUKAH,
        DayFlags.PURIM, DayFlags.SHUSHAN_PURIM, DayFlags.PUBLIC_FAST, DayFlags.ASERET_YEMEI_TESHUVA, DayFlags.NO_TACHANUN];
    var combined = 0;
    for (var i = 0; i < bits.size(); i++) {
        Test.assertMessage(bits[i] > 0 && (bits[i] & (bits[i] - 1)) == 0, "bit " + i + " is a single bit");
        Test.assertMessage((combined & bits[i]) == 0, "bit " + i + " is unused by earlier flags");
        combined = combined | bits[i];
    }
    return true;
}
