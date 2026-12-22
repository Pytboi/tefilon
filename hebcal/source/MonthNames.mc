import Toybox.Lang;

module MonthNames {
    function of(hebrewYear as Number, hebrewMonth as Number) as String {
        if (hebrewMonth >= HebrewMonths.TISHREI) {
            return autumnAndWinter(hebrewYear, hebrewMonth);
        }
        return springAndSummer(hebrewMonth);
    }

    function springAndSummer(hebrewMonth as Number) as String {
        switch (hebrewMonth) {
            case HebrewMonths.NISAN:
                return "ניסן";
            case HebrewMonths.IYAR:
                return "אייר";
            case HebrewMonths.SIVAN:
                return "סיון";
            case HebrewMonths.TAMMUZ:
                return "תמוז";
            case HebrewMonths.AV:
                return "אב";
        }
        return "אלול";
    }

    function autumnAndWinter(hebrewYear as Number, hebrewMonth as Number) as String {
        switch (hebrewMonth) {
            case HebrewMonths.TISHREI:
                return "תשרי";
            case HebrewMonths.CHESHVAN:
                return "חשון";
            case HebrewMonths.KISLEV:
                return "כסלו";
            case HebrewMonths.TEVET:
                return "טבת";
            case HebrewMonths.SHEVAT:
                return "שבט";
        }
        return adarName(hebrewYear, hebrewMonth);
    }

    function adarName(hebrewYear as Number, hebrewMonth as Number) as String {
        if (hebrewMonth == HebrewMonths.ADAR_II) {
            return "אדר ב׳";
        }
        return HebrewDate.isLeapYear(hebrewYear) ? "אדר א׳" : "אדר";
    }
}
