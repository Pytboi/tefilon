import Toybox.Graphics;
import Toybox.Lang;

module HebrewPainter {
    const HEADING_MARK = 35;
    const SUBHEADING_MARK = 36;
    const NOTE_MARK = 94;
    const ESSENTIAL_NOTE_MARK = 42;
    const FIRST_MARK = 97;
    const LAST_MARK = 110;
    const VAV = 70;
    const DAGESH = 108;
    const HOLAM = 106;
    const SHIN_DOT = 109;
    const SIN_DOT = 110;
    const CENTER_X = 104;

    function isHeading(line as String) as Boolean {
        return kindCodeOf(line) == HEADING_MARK;
    }

    function isSubheading(line as String) as Boolean {
        return kindCodeOf(line) == SUBHEADING_MARK;
    }

    function isNote(line as String) as Boolean {
        var code = kindCodeOf(line);
        return code == NOTE_MARK || code == ESSENTIAL_NOTE_MARK;
    }

    function textOf(line as String) as String {
        var hasMark = isHeading(line) || isSubheading(line) || isNote(line);
        return hasMark ? line.substring(1, line.length()) : line;
    }

    function kindCodeOf(line as String) as Number {
        return line.length() > 0 ? line.toCharArray()[0].toNumber() : 0;
    }

    function drawRightAligned(dc as Graphics.Dc, font, metrics as Array, text as String, right as Number, y as Number) as Void {
        var chars = text.toCharArray();
        drawChars(dc, font, metrics, chars, right - widthOf(metrics, chars), y);
    }

    function drawCentered(dc as Graphics.Dc, font, metrics as Array, text as String, y as Number) as Void {
        var chars = text.toCharArray();
        drawChars(dc, font, metrics, chars, CENTER_X - widthOf(metrics, chars) / 2, y);
    }

    function widthOf(metrics as Array, chars as Array) as Number {
        var width = 0;
        for (var i = 0; i < chars.size(); i++) {
            width += advance(metrics, chars[i].toNumber());
        }
        return width;
    }

    function drawChars(dc as Graphics.Dc, font, metrics as Array, chars as Array, x as Number, y as Number) as Void {
        var baseX = x;
        var baseCode = 32;
        for (var i = 0; i < chars.size(); i++) {
            var code = chars[i].toNumber();
            if (isMark(code)) {
                drawMark(dc, font, metrics, chars[i], markLeft(metrics, baseX, baseCode, code), y);
            } else {
                dc.drawText(x, y, font, chars[i].toString(), Graphics.TEXT_JUSTIFY_LEFT);
                baseX = x;
                baseCode = code;
                x += advance(metrics, code);
            }
        }
    }

    function drawMark(dc as Graphics.Dc, font, metrics as Array, mark as Char, left as Number, y as Number) as Void {
        dc.drawText(left - inkLeft(metrics, mark.toNumber()), y, font, mark.toString(), Graphics.TEXT_JUSTIFY_LEFT);
    }

    function markLeft(metrics as Array, baseX as Number, baseCode as Number, markCode as Number) as Number {
        var left = baseX + inkLeft(metrics, baseCode);
        var baseWidth = inkWidth(metrics, baseCode);
        var markWidth = inkWidth(metrics, markCode);
        if (baseCode == VAV && markCode == DAGESH) {
            return left - markWidth - 1;
        }
        if (markCode == SHIN_DOT) {
            return left + baseWidth - markWidth;
        }
        if (markCode == SIN_DOT) {
            return left;
        }
        if (markCode == HOLAM && baseCode != VAV) {
            return left - markWidth / 2;
        }
        return left + (baseWidth - markWidth) / 2;
    }

    function isMark(code as Number) as Boolean {
        return code >= FIRST_MARK && code <= LAST_MARK;
    }

    function advance(metrics as Array, code as Number) as Number {
        return (metrics[0] as ByteArray)[code - GlyphMetrics.FIRST_CODE] as Number;
    }

    function inkLeft(metrics as Array, code as Number) as Number {
        return (metrics[1] as ByteArray)[code - GlyphMetrics.FIRST_CODE] as Number;
    }

    function inkWidth(metrics as Array, code as Number) as Number {
        return (metrics[2] as ByteArray)[code - GlyphMetrics.FIRST_CODE] as Number;
    }
}
