import Toybox.Lang;
import Toybox.Math;

module SolarPosition {
    const DEGREES_PER_RADIAN = 57.29577951308232d;
    const DAYS_FROM_FIXED_TO_JULIAN = 1721424.5d;
    const JULIAN_DAY_OF_YEAR_2000 = 2451545.0d;
    const DAYS_PER_CENTURY = 36525.0d;
    const MINUTES_PER_DAY = 1440.0d;

    function centuriesSince2000(fixedDay as Number, minutesUtc as Float) as Double {
        var julianDay = fixedDay.toDouble() + DAYS_FROM_FIXED_TO_JULIAN + minutesUtc.toDouble() / MINUTES_PER_DAY;
        return (julianDay - JULIAN_DAY_OF_YEAR_2000) / DAYS_PER_CENTURY;
    }

    function radians(degrees as Double) as Double {
        return degrees / DEGREES_PER_RADIAN;
    }

    function degrees(radians as Numeric) as Double {
        return radians.toDouble() * DEGREES_PER_RADIAN;
    }

    function meanLongitude(t as Double) as Double {
        var longitude = 280.46646d + t * (36000.76983d + 0.0003032d * t);
        return longitude - 360.0d * Math.floor(longitude / 360.0d);
    }

    function meanAnomaly(t as Double) as Double {
        return 357.52911d + t * (35999.05029d - 0.0001537d * t);
    }

    function eccentricity(t as Double) as Double {
        return 0.016708634d - t * (0.000042037d + 0.0000001267d * t);
    }

    function equationOfCenter(t as Double) as Double {
        var anomaly = radians(meanAnomaly(t));
        return Math.sin(anomaly) * (1.914602d - t * (0.004817d + 0.000014d * t))
            + Math.sin(2.0d * anomaly) * (0.019993d - 0.000101d * t)
            + Math.sin(3.0d * anomaly) * 0.000289d;
    }

    function apparentLongitude(t as Double) as Double {
        var omega = 125.04d - 1934.136d * t;
        return meanLongitude(t) + equationOfCenter(t) - 0.00569d - 0.00478d * Math.sin(radians(omega));
    }

    function obliquity(t as Double) as Double {
        var mean = 23.0d + (26.0d + (21.448d - t * (46.815d + t * (0.00059d - t * 0.001813d))) / 60.0d) / 60.0d;
        return mean + 0.00256d * Math.cos(radians(125.04d - 1934.136d * t));
    }

    function declination(t as Double) as Double {
        var sine = Math.sin(radians(obliquity(t))) * Math.sin(radians(apparentLongitude(t)));
        return degrees(Math.asin(sine));
    }

    function equationOfTimeMinutes(t as Double) as Double {
        var halfObliquity = Math.tan(radians(obliquity(t)) / 2.0d);
        var y = halfObliquity * halfObliquity;
        var longitude = radians(meanLongitude(t));
        var anomaly = radians(meanAnomaly(t));
        var e = eccentricity(t);
        var radiansOfTime = y * Math.sin(2.0d * longitude) - 2.0d * e * Math.sin(anomaly)
            + 4.0d * e * y * Math.sin(anomaly) * Math.cos(2.0d * longitude)
            - 0.5d * y * y * Math.sin(4.0d * longitude) - 1.25d * e * e * Math.sin(2.0d * anomaly);
        return 4.0d * degrees(radiansOfTime);
    }
}
