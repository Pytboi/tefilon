import Toybox.Lang;
import Toybox.Math;
import Toybox.Time;

// The zmanim in minutes after local midnight, and what the time of day means for the Hebrew day.
module TodaysTimes {
    const MINUTES_PER_DAY = 1440;
    const MINUTES_PER_HALF_DAY = 720;
    const MINUTES_PER_HOUR = 60;

    function today() as Array {
        var now = Time.Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        return [now.year, now.month, now.day];
    }

    function daysAfter(date as Array, days as Number) as Array {
        return GregorianDays.dateFromFixed(fixedDay(date) + days);
    }

    function fixedDay(date as Array) as Number {
        return GregorianDays.fixedFromDate(date[0] as Number, date[1] as Number, date[2] as Number);
    }

    function nowMinutes() as Number {
        var now = Time.Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        return now.hour * MINUTES_PER_HOUR + now.min;
    }

    function localMinutes(date as Array) as Array {
        var place = PlaceLocation.current();
        var times = Zmanim.utcMinutes(date[0] as Number, date[1] as Number, date[2] as Number, place[0] as Float, place[1] as Float);
        var zone = timeZoneMinutes();
        for (var i = 0; i < times.size(); i++) {
            times[i] = (times[i] as Float) + zone;
        }
        return times;
    }

    // After midnight the evening still belongs to the day before, until dawn.
    function eveningDate() as Array {
        var date = today();
        return isBeforeDawn(nowMinutes(), localMinutes(date)) ? daysAfter(date, -1) : date;
    }

    // The civil day whose daytime is the current Hebrew day.
    function hebrewDayDate() as Array {
        var date = today();
        return isAfterNightfall(nowMinutes(), localMinutes(date)) ? daysAfter(date, 1) : date;
    }

    function isBeforeDawn(minutes as Number, times as Array) as Boolean {
        return minutes < (times[Zmanim.ALOT] as Float);
    }

    function isAfterNightfall(minutes as Number, times as Array) as Boolean {
        return minutes >= (times[Zmanim.TZEIT] as Float);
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
