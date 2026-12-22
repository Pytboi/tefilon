import Toybox.Lang;
import Toybox.Test;

module HebrewDateAssert {
    function sameDate(actual as Array, year as Number, month as Number, day as Number, label as String) as Void {
        Test.assertEqualMessage(actual[0], year, label + " year");
        Test.assertEqualMessage(actual[1], month, label + " month");
        Test.assertEqualMessage(actual[2], day, label + " day");
    }
}

(:test)
function fromGregorianMatchesRecordedHebrewDates(logger as Test.Logger) as Boolean {
    var rows = HebrewDateFixture.dateRows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        var actual = HebrewDate.fromGregorian(row[0], row[1], row[2]);
        HebrewDateAssert.sameDate(actual, row[3], row[4], row[5], "fromGregorian row " + i);
        Test.assertEqualMessage(actual[3], row[6] == 1, "fromGregorian leap row " + i);
    }
    return true;
}

(:test)
function toGregorianMatchesRecordedGregorianDates(logger as Test.Logger) as Boolean {
    var rows = HebrewDateFixture.dateRows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        var actual = HebrewDate.toGregorian(row[3], row[4], row[5]);
        HebrewDateAssert.sameDate(actual, row[0], row[1], row[2], "toGregorian row " + i);
    }
    return true;
}

(:test)
function weekdayMatchesRecordedWeekdays(logger as Test.Logger) as Boolean {
    var rows = HebrewDateFixture.dateRows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        Test.assertEqualMessage(HebrewDate.weekday(row[3], row[4], row[5]), row[7], "weekday row " + i);
    }
    return true;
}

(:test)
function daysInMonthMatchesRecordedMonthLengths(logger as Test.Logger) as Boolean {
    var rows = HebrewDateFixture.dateRows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        Test.assertEqualMessage(HebrewDate.daysInMonth(row[3], row[4]), row[8], "daysInMonth row " + i);
    }
    return true;
}

(:test)
function isLeapYearMatchesRecordedLeapYears(logger as Test.Logger) as Boolean {
    var rows = HebrewDateFixture.dateRows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        Test.assertEqualMessage(HebrewDate.isLeapYear(row[3]), row[6] == 1, "isLeapYear row " + i);
    }
    return true;
}

(:test)
function nextDayMatchesRecordedFollowingDates(logger as Test.Logger) as Boolean {
    var rows = HebrewDateFixture.dateRows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        var actual = HebrewDate.nextDay(row[3], row[4], row[5]);
        HebrewDateAssert.sameDate(actual, row[9], row[10], row[11], "nextDay row " + i);
    }
    return true;
}

(:test)
function previousDayMatchesRecordedPrecedingDates(logger as Test.Logger) as Boolean {
    var rows = HebrewDateFixture.dateRows();
    for (var i = 0; i < rows.size(); i++) {
        var row = rows[i];
        var actual = HebrewDate.previousDay(row[3], row[4], row[5]);
        HebrewDateAssert.sameDate(actual, row[12], row[13], row[14], "previousDay row " + i);
    }
    return true;
}

(:test)
function roshHashanaMatchesRecordedGregorianDatesForEveryYear5700To6000(logger as Test.Logger) as Boolean {
    var flat = HebrewDateFixture.newYearRows();
    for (var i = 0; i < flat.size(); i += 4) {
        var actual = HebrewDate.toGregorian(flat[i], 7, 1);
        HebrewDateAssert.sameDate(actual, flat[i + 1], flat[i + 2], flat[i + 3], "roshHashana " + flat[i]);
    }
    return true;
}

(:test)
function roshHashanaGregorianDatesConvertBackToFirstOfTishrei(logger as Test.Logger) as Boolean {
    var flat = HebrewDateFixture.newYearRows();
    for (var i = 0; i < flat.size(); i += 4) {
        var actual = HebrewDate.fromGregorian(flat[i + 1], flat[i + 2], flat[i + 3]);
        HebrewDateAssert.sameDate(actual, flat[i], 7, 1, "gregorian to roshHashana " + flat[i]);
    }
    return true;
}

(:test)
function walkingForwardThroughRegularYearTakes354Days(logger as Test.Logger) as Boolean {
    return stepsFromRoshHashanaToNext(5786) == 354;
}

(:test)
function walkingForwardThroughLeapYearTakes385Days(logger as Test.Logger) as Boolean {
    return stepsFromRoshHashanaToNext(5787) == 385;
}

(:test)
function walkingForwardThroughCompleteYearTakes355Days(logger as Test.Logger) as Boolean {
    return stepsFromRoshHashanaToNext(5788) == 355;
}

(:test)
function walkingBackwardRetracesWalkingForward(logger as Test.Logger) as Boolean {
    var date = [5787, 7, 1] as Array<Number>;
    for (var i = 0; i < 385; i++) {
        var following = HebrewDate.nextDay(date[0], date[1], date[2]);
        var back = HebrewDate.previousDay(following[0], following[1], following[2]);
        HebrewDateAssert.sameDate(back, date[0], date[1], date[2], "walk back day " + i);
        date = following;
    }
    return true;
}

(:test)
function weekdayAdvancesByOneEachDayAcrossLeapYear(logger as Test.Logger) as Boolean {
    var date = [5787, 7, 1] as Array<Number>;
    var weekday = HebrewDate.weekday(5787, 7, 1);
    for (var i = 0; i < 385; i++) {
        date = HebrewDate.nextDay(date[0], date[1], date[2]);
        weekday = (weekday + 1) % 7;
        Test.assertEqualMessage(HebrewDate.weekday(date[0], date[1], date[2]), weekday, "weekday day " + i);
    }
    return true;
}

function stepsFromRoshHashanaToNext(year as Number) as Number {
    var date = [year, 7, 1] as Array<Number>;
    var steps = 0;
    do {
        date = HebrewDate.nextDay(date[0], date[1], date[2]);
        steps++;
    } while (date[0] == year);
    return steps;
}
