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
    const HEADER_Y = 16;
    const FOOTER_Y = 172;
    const HEADING_RAISE = 4;
    const NOTE_COLOR = 0x00AAFF;

    var book as TextBook;
    var topLine as Number;
    var mode as Number;
    var autoIntervalMs as Number;
    private var _font;
    private var _largeFont;
    private var _smallFont;
    private var _safeReturn as SafeReturn = new SafeReturn();
    private var _timer as Timer.Timer or Null = null;

    function initialize(textBook as TextBook) {
        View.initialize();
        book = textBook;
        topLine = book.visible.closestTo(ReadingPlace.load(book));
        mode = PrayerDay.numberSetting("scroll_mode", ScrollMode.LINES);
        autoIntervalMs = PrayerDay.numberSetting("auto_ms", 3000);
    }

    function onLayout(dc as Graphics.Dc) as Void {
        _font = WatchUi.loadResource(book.style.fontId);
        _largeFont = Fonts.large();
        _smallFont = Fonts.small();
    }

    function onShow() as Void {
        if (mode == ScrollMode.AUTO) {
            startAuto();
        }
    }

    function onHide() as Void {
        stopAuto();
        _safeReturn.cancel();
        if (_safeReturn.hasFailed) {
            ReadingPlace.forget(book);
            return;
        }
        ReadingPlace.save(book, topLine);
        Application.Storage.setValue("scroll_mode", mode);
        Application.Storage.setValue("auto_ms", autoIntervalMs);
    }

    function onUpdate(dc as Graphics.Dc) as Void {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        if (_safeReturn.hasFailed) {
            return;
        }
        try {
            drawHeader(dc);
            drawContent(dc);
            drawFooter(dc);
        } catch (error) {
            stopAuto();
            _safeReturn.fail(error);
        }
    }

    function scrollBy(lines as Number) as Void {
        topLine = moved(topLine, lines);
        WatchUi.requestUpdate();
    }

    function scrollStep() as Number {
        return mode == ScrollMode.PAGES ? Layout.CONTENT_LINES - 1 : 1;
    }

    function jumpTo(line as Number) as Void {
        topLine = book.visible.closestTo(line);
        WatchUi.requestUpdate();
    }

    function jumpToNextHeading() as Void {
        jumpTo(book.nextHeadingAfter(topLine));
    }

    function jumpToNextSubheadingFrom(line as Number) as Void {
        jumpTo(book.nextSubheadingAfter(line));
    }

    function jumpToPreviousSubheadingFrom(line as Number) as Void {
        jumpTo(book.previousSubheadingBefore(line));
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
        if (book.visible.after(topLine) == topLine) {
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
            HebrewPainter.drawCentered(dc, _smallFont, Fonts.smallMetrics(), book.headingTitles[heading], HEADER_Y);
        }
    }

    private function drawContent(dc as Graphics.Dc) as Void {
        var index = topLine;
        for (var slot = 0; slot < Layout.CONTENT_LINES; slot++) {
            drawLine(dc, book.line(index), Layout.CONTENT_TOP + slot * Layout.LINE_HEIGHT);
            var next = book.visible.after(index);
            if (next == index) {
                return;
            }
            index = next;
        }
    }

    private function moved(from as Number, steps as Number) as Number {
        var index = from;
        for (var remaining = steps.abs(); remaining > 0; remaining--) {
            index = steps < 0 ? book.visible.before(index) : book.visible.after(index);
        }
        return index;
    }

    private function drawLine(dc as Graphics.Dc, line as String, y as Number) as Void {
        var isHeading = HebrewPainter.isHeading(line);
        if (isHeading || HebrewPainter.isSubheading(line)) {
            dc.setColor(isHeading ? Graphics.COLOR_YELLOW : Graphics.COLOR_RED, Graphics.COLOR_TRANSPARENT);
            HebrewPainter.drawCentered(dc, _largeFont, Fonts.largeMetrics(), HebrewPainter.textOf(line), y - HEADING_RAISE);
        } else {
            dc.setColor(HebrewPainter.isNote(line) ? NOTE_COLOR : Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
            HebrewPainter.drawRightAligned(dc, _font, book.style.metrics, HebrewPainter.textOf(line), Layout.TEXT_RIGHT, y);
        }
    }

    private function drawFooter(dc as Graphics.Dc) as Void {
        dc.setColor(Graphics.COLOR_DK_GRAY, Graphics.COLOR_TRANSPARENT);
        if (mode == ScrollMode.AUTO) {
            HebrewPainter.drawCentered(dc, _smallFont, Fonts.smallMetrics(), UiText.AUTO, FOOTER_Y);
        }
        dc.drawText(104, FOOTER_Y + 14, Graphics.FONT_XTINY, book.visible.percentAt(topLine).toString() + "%", Graphics.TEXT_JUSTIFY_CENTER);
    }

    private function clamp(value as Number, low as Number, high as Number) as Number {
        return value < low ? low : (value > high ? high : value);
    }
}
