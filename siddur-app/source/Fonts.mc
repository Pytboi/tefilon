import Toybox.Lang;
import Toybox.WatchUi;

module Fonts {
    var _large = null;
    var _small = null;
    var _largeMetrics = null;
    var _smallMetrics = null;

    function large() {
        if (_large == null) {
            _large = WatchUi.loadResource(Rez.Fonts.hebrew_large);
        }
        return _large;
    }

    function small() {
        if (_small == null) {
            _small = WatchUi.loadResource(Rez.Fonts.hebrew_small);
        }
        return _small;
    }

    function largeMetrics() as Array {
        if (_largeMetrics == null) {
            _largeMetrics = GlyphMetrics.large();
        }
        return _largeMetrics as Array;
    }

    function smallMetrics() as Array {
        if (_smallMetrics == null) {
            _smallMetrics = GlyphMetrics.small();
        }
        return _smallMetrics as Array;
    }
}
