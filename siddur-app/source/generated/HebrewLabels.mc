import Toybox.Lang;

module HebrewLabels {
    const FIRST_YEAR = 5786;
    const LAST_YEAR = 5840;
    const LEAP_ADAR_FIRST_INDEX = 14;
    const DAYS = ["", "'A", "'B", "'C", "'D", "'E", "'F", "'G", "'H", "'I", "'J", "A\"J", "B\"J", "C\"J", "D\"J", "F\"I", "G\"I", "G\"J", "H\"J", "I\"J", "'L", "A\"L", "B\"L", "C\"L", "D\"L", "E\"L", "F\"L", "G\"L", "H\"L", "I\"L", "'M"];
    const MONTHS = ["", "PRJQB", "YJJAB", "PFJRB", "GFO@B", "BAB", "MFMAB", "JYZ@B", "PFZHB", "FMRLB", "@BIB", "IBZB", "YDAB", "'B YDAB", "'A YDAB"];
    const YEARS = ["F\"UZ@", "G\"UZ@", "H\"UZ@", "I\"UZ@", "W\"Z@", "A\"WZ@", "B\"WZ@", "C\"WZ@", "D\"WZ@", "E\"WZ@", "F\"WZ@", "G\"WZ@", "H\"WZ@", "I\"WZ@", "@\"@", "A\"@@", "B\"@@", "C\"@@", "D\"@@", "E\"@@", "F\"@@", "G\"@@", "H\"@@", "I\"@@", "J\"@@", "A\"J@@", "B\"J@@", "C\"J@@", "D\"J@@", "F\"I@@", "G\"I@@", "G\"J@@", "H\"J@@", "I\"J@@", "L\"@@", "A\"L@@", "B\"L@@", "C\"L@@", "D\"L@@", "E\"L@@", "F\"L@@", "G\"L@@", "H\"L@@", "I\"L@@", "M\"@@", "A\"M@@", "B\"M@@", "C\"M@@", "D\"M@@", "E\"M@@", "F\"M@@", "G\"M@@", "H\"M@@", "I\"M@@", "O\"@@"];

    function dateLine(year as Number, month as Number, day as Number) as String {
        if (year < FIRST_YEAR || year > LAST_YEAR) {
            return "";
        }
        var monthIndex = month == 12 && HebrewDate.isLeapYear(year) ? LEAP_ADAR_FIRST_INDEX : month;
        return YEARS[year - FIRST_YEAR] + " " + MONTHS[monthIndex] + " " + DAYS[day];
    }
}
