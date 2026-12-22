import Toybox.Application;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Timer;
import Toybox.WatchUi;

module ScrollMode {
    const LINES = 0;
    const PAGES = 1;
    const AUTO = 2;
}

class ReaderView extends WatchUi.View {
    const AUTO_STEP_MS = 500;
    const AUTO_SLOWEST_MS = 8000;
    const AUTO_FASTEST_MS = 1000;
    const HEADER_Y = 14;
    const FOOTER_Y = 172;
    const HEADING_RAISE = 4;
    const NOTE_COLOR = 0x00AAFF;

    var book as TextBook;
    var topLine as Number;
    var mode as Number;
    var autoIntervalMs as Number;
    private var _font;
    private var _largeFont;
    private var _flags as Number;
    private var _showNotes as Boolean;
    private var _timer as Timer.Timer or Null = null;

    function initialize(textBook as TextBook, startLine as Number or Null) {
        View.initialize();
        book = textBook;
        _flags = textBook.flags;
        _showNotes = PrayerDay.setting(PrayerDay.SHOW_NOTES_KEY, true);
        topLine = startLine != null ? startLine : storedNumber("pos_" + book.name, 0);
        mode = storedNumber("scroll_mode", ScrollMode.LINES);
        autoIntervalMs = storedNumber("auto_ms", 3000);
    }

    function onLayout(dc as Graphics.Dc) as Void {
        _font = WatchUi.loadResource(Rez.Fonts.hebrew);
        _largeFont = WatchUi.loadResource(Rez.Fonts.hebrew_large);
    }

    function onShow() as Void {
        if (mode == ScrollMode.AUTO) {
            startAuto();
        }
    }

    function onHide() as Void {
        stopAuto();
        Application.Storage.setValue("pos_" + book.name, topLine);
        Application.Storage.setValue("scroll_mode", mode);
        Application.Storage.setValue("auto_ms", autoIntervalMs);
    }

    function onUpdate(dc as Graphics.Dc) as Void {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        drawHeader(dc);
        drawContent(dc);
        drawFooter(dc);
    }

    function scrollBy(lines as Number) as Void {
        topLine = moveVisible(topLine, lines);
        WatchUi.requestUpdate();
    }

    function scrollStep() as Number {
        return mode == ScrollMode.PAGES ? Layout.CONTENT_LINES - 1 : 1;
    }

    function jumpTo(line as Number) as Void {
        topLine = clampTop(line);
        WatchUi.requestUpdate();
    }

    function jumpToNextHeading() as Void {
        jumpTo(book.nextHeadingAfter(topLine));
    }

    function jumpToNextSubheadingFrom(line as Number) as Void {
        jumpTo(book.nextSubheadingAfter(line));
    }

    function setMode(newMode as Number) as Void {
        mode = newMode;
        stopAuto();
        if (mode == ScrollMode.AUTO) {
            startAuto();
        }
        WatchUi.requestUpdate();
    }

    function changeAutoSpeed(stepMs as Number) as Void {
        autoIntervalMs = clamp(autoIntervalMs + stepMs, AUTO_FASTEST_MS, AUTO_SLOWEST_MS);
        stopAuto();
        startAuto();
        WatchUi.requestUpdate();
    }

    function onAutoTick() as Void {
        if (moveVisible(topLine, 1) == topLine) {
            setMode(ScrollMode.LINES);
            return;
        }
        scrollBy(1);
    }

    private function startAuto() as Void {
        _timer = new Timer.Timer();
        _timer.start(method(:onAutoTick), autoIntervalMs, true);
    }

    private function stopAuto() as Void {
        if (_timer != null) {
            _timer.stop();
            _timer = null;
        }
    }

    private function drawHeader(dc as Graphics.Dc) as Void {
        var heading = book.headingIndexAt(topLine);
        if (heading >= 0 && book.headingLines[heading] != topLine) {
            dc.setColor(Graphics.COLOR_LT_GRAY, Graphics.COLOR_TRANSPARENT);
            HebrewPainter.drawCentered(dc, _font, GlyphMetrics.REGULAR, book.headingTitles[heading], HEADER_Y);
        }
    }

    private function drawContent(dc as Graphics.Dc) as Void {
        var slot = 0;
        for (var index = topLine; slot < Layout.CONTENT_LINES && index < book.lineCount(); index++) {
            var line = book.line(index);
            if (isVisible(line)) {
                drawLine(dc, line, Layout.CONTENT_TOP + slot * Layout.LINE_HEIGHT);
                slot++;
            }
        }
    }

    private function isVisible(line as String) as Boolean {
        var id = HebrewPainter.tagId(line);
        if (id >= 0 && !DayCondition.isMet(id, _flags)) {
            return false;
        }
        return _showNotes || !HebrewPainter.isHideableNote(line);
    }

    private function moveVisible(from as Number, steps as Number) as Number {
        var index = from;
        for (var remaining = steps.abs(); remaining > 0; remaining--) {
            var next = nextVisible(index, steps < 0 ? -1 : 1);
            if (next == index) {
                break;
            }
            index = next;
        }
        return index;
    }

    private function nextVisible(index as Number, direction as Number) as Number {
        for (var candidate = index + direction; candidate >= 0 && candidate < book.lineCount(); candidate += direction) {
            if (isVisible(book.line(candidate))) {
                return candidate;
            }
        }
        return index;
    }

    private function drawLine(dc as Graphics.Dc, line as String, y as Number) as Void {
        var isHeading = HebrewPainter.isHeading(line);
        if (isHeading || HebrewPainter.isSubheading(line)) {
            dc.setColor(isHeading ? Graphics.COLOR_YELLOW : Graphics.COLOR_RED, Graphics.COLOR_TRANSPARENT);
            HebrewPainter.drawCentered(dc, _largeFont, GlyphMetrics.LARGE, HebrewPainter.textOf(line), y - HEADING_RAISE);
        } else {
            dc.setColor(HebrewPainter.isAnyNote(line) ? NOTE_COLOR : Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
            HebrewPainter.drawRightAligned(dc, _font, GlyphMetrics.REGULAR, HebrewPainter.textOf(line), Layout.TEXT_RIGHT, y);
        }
    }

    private function drawFooter(dc as Graphics.Dc) as Void {
        dc.setColor(Graphics.COLOR_DK_GRAY, Graphics.COLOR_TRANSPARENT);
        if (mode == ScrollMode.AUTO) {
            HebrewPainter.drawCentered(dc, _font, GlyphMetrics.REGULAR, UiText.AUTO, FOOTER_Y);
        }
        var progress = book.lineCount() > 0 ? (topLine * 100) / book.lineCount() : 0;
        dc.drawText(104, FOOTER_Y + 14, Graphics.FONT_XTINY, progress.toString() + "%", Graphics.TEXT_JUSTIFY_CENTER);
    }

    private function clampTop(line as Number) as Number {
        return clamp(line, 0, maxTop());
    }

    private function maxTop() as Number {
        var last = book.lineCount() - Layout.CONTENT_LINES;
        return last > 0 ? last : 0;
    }

    private function clamp(value as Number, low as Number, high as Number) as Number {
        return value < low ? low : (value > high ? high : value);
    }

    private function storedNumber(key as String, fallback as Number) as Number {
        var value = Application.Storage.getValue(key);
        return value instanceof Number ? value : fallback;
    }
}
