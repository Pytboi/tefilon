import Toybox.Lang;
import Toybox.Math;

module Zmanim {
    const NETZ = 0;
    const SHKIA = 1;
    const SOF_ZMAN_SHEMA = 2;
    const SOF_ZMAN_TEFILLA = 3;
    const CHATZOT = 4;
    const MINCHA_GEDOLA = 5;
    const PLAG = 6;
    const ALOT = 7;
    const TZEIT = 8;
    const SUNRISE_SIDE = 1.0d;
    const SUNSET_SIDE = -1.0d;
    const ZENITH_AT_SUNRISE = 90.833d;
    const NOON_MINUTES = 720.0d;
    const MINUTES_PER_LONGITUDE_DEGREE = 4.0d;
    const ALOT_MINUTES_BEFORE_SUNRISE = 72.0;
    const TZEIT_SEASONAL_MINUTES_AFTER_SUNSET = 13.5;
    const SEASONAL_HOURS_PER_DAY = 12.0;
    const MINUTES_PER_HOUR = 60.0;

    function utcMinutes(year as Number, month as Number, day as Number, latitude as Float, longitude as Float) as Array {
        var fixedDay = GregorianDays.fixedFromDate(year, month, day);
        var sunrise = sunEvent(fixedDay, latitude, longitude, SUNRISE_SIDE);
        var sunset = sunEvent(fixedDay, latitude, longitude, SUNSET_SIDE);
        return fromSunriseAndSunset(sunrise, sunset);
    }

    function fromSunriseAndSunset(sunrise as Float, sunset as Float) as Array {
        var hour = (sunset - sunrise) / SEASONAL_HOURS_PER_DAY;
        return [
            sunrise, sunset, sunrise + 3.0 * hour, sunrise + 4.0 * hour, sunrise + 6.0 * hour,
            sunrise + 6.5 * hour, sunset - 1.25 * hour, sunrise - ALOT_MINUTES_BEFORE_SUNRISE,
            sunset + TZEIT_SEASONAL_MINUTES_AFTER_SUNSET * hour / MINUTES_PER_HOUR
        ];
    }

    function sunEvent(fixedDay as Number, latitude as Float, longitude as Float, side as Double) as Float {
        var minutes = NOON_MINUTES;
        for (var pass = 0; pass < 2; pass++) {
            minutes = minutesOfSunEvent(fixedDay, minutes.toFloat(), latitude, longitude, side);
        }
        return minutes.toFloat();
    }

    function minutesOfSunEvent(fixedDay as Number, minutesUtc as Float, latitude as Float, longitude as Float, side as Double) as Double {
        var t = SolarPosition.centuriesSince2000(fixedDay, minutesUtc);
        var hourAngle = hourAngleDegrees(latitude.toDouble(), SolarPosition.declination(t));
        var offset = longitude.toDouble() + side * hourAngle;
        return NOON_MINUTES - MINUTES_PER_LONGITUDE_DEGREE * offset - SolarPosition.equationOfTimeMinutes(t);
    }

    function hourAngleDegrees(latitude as Double, declination as Double) as Double {
        var phi = SolarPosition.radians(latitude);
        var delta = SolarPosition.radians(declination);
        var cosine = Math.cos(SolarPosition.radians(ZENITH_AT_SUNRISE)) / (Math.cos(phi) * Math.cos(delta)) - Math.tan(phi) * Math.tan(delta);
        return SolarPosition.degrees(Math.acos(clamp(cosine)));
    }

    function clamp(value as Double) as Double {
        return value < -1.0d ? -1.0d : (value > 1.0d ? 1.0d : value);
    }
}
