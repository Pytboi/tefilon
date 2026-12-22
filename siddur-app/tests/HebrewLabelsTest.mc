import Toybox.Lang;
import Toybox.Test;

(:test)
function theDateLineHasTheYearThenTheMonthThenTheDayInDrawingOrder(logger as Test.Logger) as Boolean {
    Test.assertEqualMessage(HebrewLabels.dateLine(5787, 10, 11), "G\"UZ@ @BIB A\"J", "11 Tevet 5787");
    return true;
}

(:test)
function adarInALeapYearIsTheFirstAdar(logger as Test.Logger) as Boolean {
    var leapYear = 5787;
    Test.assertMessage(HebrewDate.isLeapYear(leapYear), "5787 is a leap year");
    Test.assertEqualMessage(HebrewLabels.dateLine(leapYear, 12, 1), "G\"UZ@ 'A YDAB 'A", "1 Adar I 5787");
    return true;
}

(:test)
function aYearOutsideTheTableGivesAnEmptyLine(logger as Test.Logger) as Boolean {
    Test.assertEqualMessage(HebrewLabels.dateLine(5700, 10, 11), "", "5700");
    return true;
}
