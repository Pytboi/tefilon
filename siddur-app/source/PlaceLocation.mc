import Toybox.Application;
import Toybox.Lang;
import Toybox.Position;

module PlaceLocation {
    const DEFAULT_LATITUDE = 31.778;
    const DEFAULT_LONGITUDE = 35.235;
    const LATITUDE_KEY = "latitude";
    const LONGITUDE_KEY = "longitude";
    const HIGHEST_LATITUDE = 90.0;

    const FROM_WATCH = 0;
    const FROM_STORAGE = 1;
    const FROM_DEFAULT = 2;

    function current() as Array {
        var known = usableDegrees(Position.getInfo());
        if (known != null) {
            return remember(known);
        }
        return [storedDegrees(LATITUDE_KEY, DEFAULT_LATITUDE), storedDegrees(LONGITUDE_KEY, DEFAULT_LONGITUDE)];
    }

    function source() as Number {
        if (usableDegrees(Position.getInfo()) != null) {
            return FROM_WATCH;
        }
        return Application.Storage.getValue(LATITUDE_KEY) instanceof Float ? FROM_STORAGE : FROM_DEFAULT;
    }

    // Some watches report a position outside the globe when they have none.
    function usableDegrees(info as Position.Info) as Array or Null {
        if (info.position == null || info.accuracy == null || info.accuracy < Position.QUALITY_LAST_KNOWN) {
            return null;
        }
        var degrees = info.position.toDegrees();
        return degrees[0].abs() < HIGHEST_LATITUDE ? degrees : null;
    }

    function remember(degrees as Array) as Array {
        var place = [degrees[0].toFloat(), degrees[1].toFloat()];
        if (Application.Storage.getValue(LATITUDE_KEY) != place[0] || Application.Storage.getValue(LONGITUDE_KEY) != place[1]) {
            Application.Storage.setValue(LATITUDE_KEY, place[0]);
            Application.Storage.setValue(LONGITUDE_KEY, place[1]);
        }
        return place;
    }

    function storedDegrees(key as String, fallback as Float) as Float {
        var stored = Application.Storage.getValue(key);
        return stored instanceof Float ? stored : fallback;
    }
}

// Asks the watch for its position once, while a screen that needs it is open.
class PlaceRequest {
    var isSearching as Boolean = false;
    private var _onAnswer as Method;

    function initialize(onAnswer as Method) {
        _onAnswer = onAnswer;
    }

    function start() as Void {
        isSearching = true;
        try {
            Position.enableLocationEvents(Position.LOCATION_ONE_SHOT, method(:onPosition));
        } catch (error) {
            isSearching = false;
            SafeReturn.report(error);
        }
    }

    function stop() as Void {
        if (isSearching) {
            isSearching = false;
            Position.enableLocationEvents(Position.LOCATION_DISABLE, method(:onPosition));
        }
    }

    function onPosition(info as Position.Info) as Void {
        isSearching = false;
        var degrees = PlaceLocation.usableDegrees(info);
        if (degrees != null) {
            PlaceLocation.remember(degrees);
        }
        _onAnswer.invoke();
    }
}
