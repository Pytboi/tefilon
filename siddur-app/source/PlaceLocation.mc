import Toybox.Application;
import Toybox.Lang;
import Toybox.Position;

module PlaceLocation {
    const DEFAULT_LATITUDE = 31.778;
    const DEFAULT_LONGITUDE = 35.235;
    const LATITUDE_KEY = "latitude";
    const LONGITUDE_KEY = "longitude";

    function current() as Array {
        var info = Position.getInfo();
        if (info.position != null && info.accuracy >= Position.QUALITY_POOR) {
            return remember(info.position.toDegrees());
        }
        return [storedDegrees(LATITUDE_KEY, DEFAULT_LATITUDE), storedDegrees(LONGITUDE_KEY, DEFAULT_LONGITUDE)];
    }

    function remember(degrees as Array) as Array {
        Application.Storage.setValue(LATITUDE_KEY, degrees[0].toFloat());
        Application.Storage.setValue(LONGITUDE_KEY, degrees[1].toFloat());
        return [degrees[0].toFloat(), degrees[1].toFloat()];
    }

    function storedDegrees(key as String, fallback as Float) as Float {
        var stored = Application.Storage.getValue(key);
        return stored instanceof Float ? stored : fallback;
    }
}
