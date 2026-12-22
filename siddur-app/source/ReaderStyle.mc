import Toybox.Lang;

// The prayers have no nikud, so they fit a larger font in the same line height as Tehillim.
class ReaderStyle {
    var fontId;
    var metrics as Array;

    function initialize(id, glyphMetrics as Array) {
        fontId = id;
        metrics = glyphMetrics;
    }

    static function regular() as ReaderStyle {
        return new ReaderStyle(Rez.Fonts.hebrew, GlyphMetrics.regular());
    }

    static function prayer() as ReaderStyle {
        return new ReaderStyle(Rez.Fonts.hebrew_prayer, GlyphMetrics.prayer());
    }
}
