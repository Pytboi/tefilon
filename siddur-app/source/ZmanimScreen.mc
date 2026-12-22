import Toybox.Lang;
import Toybox.Math;
import Toybox.Time;
import Toybox.WatchUi;

module ZmanimScreen {
    const MINUTES_PER_DAY = 1440;
    const MINUTES_PER_HALF_DAY = 720;
    const MINUTES_PER_HOUR = 60;
    const NAMES_IN_ORDER = [
        [Zmanim.ALOT, UiText.ZMAN_ALOT], [Zmanim.NETZ, UiText.ZMAN_NETZ], [Zmanim.SOF_ZMAN_SHEMA, UiText.ZMAN_SHEMA],
        [Zmanim.SOF_ZMAN_TEFILLA, UiText.ZMAN_TEFILLA], [Zmanim.CHATZOT, UiText.ZMAN_CHATZOT],
        [Zmanim.MINCHA_GEDOLA, UiText.ZMAN_MINCHA_GEDOLA], [Zmanim.PLAG, UiText.ZMAN_PLAG],
        [Zmanim.SHKIA, UiText.ZMAN_SHKIA], [Zmanim.TZEIT, UiText.ZMAN_TZEIT]
    ];

    function rows() as Array {
        var today = Time.Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        var place = PlaceLocation.current();
        var times = Zmanim.utcMinutes(today.year, today.month, today.day, place[0] as Float, place[1] as Float);
        var zone = timeZoneMinutes();
        var result = [];
        for (var i = 0; i < NAMES_IN_ORDER.size(); i++) {
            var entry = NAMES_IN_ORDER[i] as Array;
            result.add(clockText((times[entry[0] as Number] as Float) + zone) + " " + (entry[1] as String));
        }
        return result;
    }

    function timeZoneMinutes() as Number {
        var now = Time.now();
        var local = Time.Gregorian.info(now, Time.FORMAT_SHORT);
        var utc = Time.Gregorian.utcInfo(now, Time.FORMAT_SHORT);
        var difference = (local.hour * MINUTES_PER_HOUR + local.min) - (utc.hour * MINUTES_PER_HOUR + utc.min);
        return wrapToHalfDay(difference);
    }

    function wrapToHalfDay(minutes as Number) as Number {
        if (minutes > MINUTES_PER_HALF_DAY) {
            return minutes - MINUTES_PER_DAY;
        }
        return minutes < -MINUTES_PER_HALF_DAY ? minutes + MINUTES_PER_DAY : minutes;
    }

    function clockText(minutes as Float) as String {
        var whole = (Math.round(minutes).toNumber() % MINUTES_PER_DAY + MINUTES_PER_DAY) % MINUTES_PER_DAY;
        return twoDigits(whole / MINUTES_PER_HOUR) + ":" + twoDigits(whole % MINUTES_PER_HOUR);
    }

    function twoDigits(number as Number) as String {
        return number < 10 ? "0" + number : number.toString();
    }
}
