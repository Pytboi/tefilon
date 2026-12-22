import Toybox.Application;
import Toybox.Lang;
import Toybox.Time;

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

    function flags() as Number {
        var stored = Application.Storage.getValue(TEST_FLAGS_KEY);
        return stored instanceof Number ? stored : flagsForToday();
    }

    function eveningFlags() as Number {
        var stored = Application.Storage.getValue(TEST_FLAGS_KEY);
        return stored instanceof Number ? stored : withStoredSettings(flagsForTonight());
    }

    function flagsForTonight() as Number {
        var today = Time.Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        return PrayerCalendar.eveningFlagsFor(today.year, today.month, today.day, setting(IN_ISRAEL_KEY, true), setting(IN_JERUSALEM_KEY, false));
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

    function flagsForToday() as Number {
        var today = Time.Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        var calendar = PrayerCalendar.flagsFor(today.year, today.month, today.day, setting(IN_ISRAEL_KEY, true), setting(IN_JERUSALEM_KEY, false));
        return withStoredSettings(calendar);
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
    function isMet(id as Number, flags as Number) as Boolean {
        var required = Conditions.ALL[id];
        var anyOf = Conditions.ANY[id];
        var forbidden = Conditions.NONE[id];
        return (flags & required) == required && (anyOf == 0 || (flags & anyOf) != 0) && (flags & forbidden) == 0;
    }
}
