import Toybox.Lang;

module PurimDays {
    function isPurim(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Boolean {
        return hebrewMonth == HebrewMonths.purimMonth(hebrewYear) && hebrewDay == 14;
    }

    function isShushanPurim(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Boolean {
        return hebrewMonth == HebrewMonths.purimMonth(hebrewYear) && hebrewDay == 15;
    }

    function isPurimKatan(hebrewYear as Number, hebrewMonth as Number, hebrewDay as Number) as Boolean {
        return HebrewDate.isLeapYear(hebrewYear) && hebrewMonth == HebrewMonths.ADAR && hebrewDay == 14;
    }
}
