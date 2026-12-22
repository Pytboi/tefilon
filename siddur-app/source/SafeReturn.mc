import Toybox.Lang;
import Toybox.System;
import Toybox.Timer;
import Toybox.WatchUi;

// Closes a screen that failed, so the home screen under it is shown again instead of the app closing.
// A screen cannot be closed while it is being drawn, so it is closed a moment later.
class SafeReturn {
    const DELAY_MS = 50;
    var hasFailed as Boolean = false;
    private var _timer as Timer.Timer or Null = null;

    function fail(error as Lang.Exception) as Void {
        if (hasFailed) {
            return;
        }
        hasFailed = true;
        report(error);
        _timer = new Timer.Timer();
        _timer.start(method(:closeScreen), DELAY_MS, false);
    }

    // The screen is already closing for another reason, so nothing else may be closed.
    function cancel() as Void {
        if (_timer != null) {
            _timer.stop();
            _timer = null;
        }
    }

    function closeScreen() as Void {
        _timer = null;
        WatchUi.popView(WatchUi.SLIDE_RIGHT);
    }

    static function report(error as Lang.Exception) as Void {
        System.println("screen failed: " + error.getErrorMessage());
    }
}
