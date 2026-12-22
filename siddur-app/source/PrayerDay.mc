import Toybox.Application;
import Toybox.WatchUi;
import Toybox.Lang;

module PrayerDay {
    const TEST_FLAGS_KEY = "test_flags";
    const IN_ISRAEL_KEY = "in_israel";
    const IN_JERUSALEM_KEY = "in_jerusalem";
    const MOURNER_HOUSE_KEY = "mourner_house";
    const ISRAEL_DAY_HALLEL_KEY = "israel_day_hallel";
    const PUBLIC_FAST_KEY = "public_fast";
    const PRAYING_ALONE_KEY = "praying_alone";
    const SHOW_NOTES_KEY = "show_notes";
    const SCROLL_SPEED_KEY = "auto_ms";

    // Each of these gives [flags, night of the omer]. The night is 0 where the omer is not counted.
    function daytime() as Array {
        return [flags(), 0];
    }

    function evening() as Array {
        var date = TodaysTimes.eveningDate();
        return [testFlagsOr(eveningFlagsOn(date)), omerNightAfter(date)];
    }

    function hebrewDay() as Array {
        return [testFlagsOr(flagsOn(TodaysTimes.hebrewDayDate())), 0];
    }

    function flags() as Number {
        return testFlagsOr(flagsOn(TodaysTimes.today()));
    }

    function testFlagsOr(real as Number) as Number {
        return numberSetting(TEST_FLAGS_KEY, real);
    }

    function flagsOn(date as Array) as Number {
        return withStoredSettings(PrayerCalendar.flagsFor(date[0] as Number, date[1] as Number, date[2] as Number, setting(IN_ISRAEL_KEY, true), setting(IN_JERUSALEM_KEY, false)));
    }

    function eveningFlagsOn(date as Array) as Number {
        return withStoredSettings(PrayerCalendar.eveningFlagsFor(date[0] as Number, date[1] as Number, date[2] as Number, setting(IN_ISRAEL_KEY, true), setting(IN_JERUSALEM_KEY, false)));
    }

    function omerNightAfter(date as Array) as Number {
        var next = TodaysTimes.daysAfter(date, 1);
        var hebrew = HebrewDate.fromGregorian(next[0] as Number, next[1] as Number, next[2] as Number);
        return DayFlags.omerDay(hebrew[1] as Number, hebrew[2] as Number);
    }

    function withStoredSettings(calendar as Number) as Number {
        var withFast = withPublicFast(calendar, setting(PUBLIC_FAST_KEY, false));
        var withCompany = withPrayingAlone(withFast, setting(PRAYING_ALONE_KEY, false));
        return withSettings(withCompany, setting(MOURNER_HOUSE_KEY, false), setting(ISRAEL_DAY_HALLEL_KEY, true));
    }

    function withPublicFast(flags as Number, isDeclared as Boolean) as Number {
        return isDeclared ? flags | PrayerFlags.PUBLIC_FAST : flags;
    }

    function withPrayingAlone(flags as Number, isAlone as Boolean) as Number {
        return isAlone ? flags | PrayerFlags.PRAYING_ALONE : flags & ~PrayerFlags.PRAYING_ALONE;
    }

    function withSettings(calendar as Number, mournerHouse as Boolean, israelDayHallel as Boolean) as Number {
        var withoutHallel = israelDayHallel ? calendar : calendar & ~PrayerFlags.ISRAEL_DAY_HALLEL;
        return withoutHallel | (mournerHouse ? PrayerFlags.MOURNER_HOUSE : 0);
    }

    function numberSetting(key as String, fallback as Number) as Number {
        var stored = Application.Storage.getValue(key);
        return stored instanceof Number ? stored : fallback;
    }

    function setting(key as String, fallback as Boolean) as Boolean {
        var stored = Application.Storage.getValue(key);
        return stored instanceof Boolean ? stored : fallback;
    }
}

module DayCondition {
    const ANY_NIGHT_OF_THE_OMER = -1;

    // Every condition is checked once when a book opens. Its lines then only look up the answer.
    function table(flags as Number, omerNight as Number) as Array {
        var masks = WatchUi.loadResource(Rez.JsonData.conditions) as Array;
        var required = masks[0] as Array;
        var answers = new [required.size()];
        for (var id = 0; id < answers.size(); id++) {
            answers[id] = isMet(masks, id, flags) && isNightMet((masks[3] as Array)[id] as Number, omerNight);
        }
        return answers;
    }

    function isMet(masks as Array, id as Number, flags as Number) as Boolean {
        var required = (masks[0] as Array)[id] as Number;
        var anyOf = (masks[1] as Array)[id] as Number;
        var forbidden = (masks[2] as Array)[id] as Number;
        return (flags & required) == required && (anyOf == 0 || (flags & anyOf) != 0) && (flags & forbidden) == 0;
    }

    function isNightMet(required as Number, omerNight as Number) as Boolean {
        return required == 0 || required == omerNight || (required == ANY_NIGHT_OF_THE_OMER && omerNight > 0);
    }
}
