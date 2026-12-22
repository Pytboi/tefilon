import Toybox.Lang;
import Toybox.WatchUi;
import Toybox.Test;

function readerOfShacharit() as ReaderView {
    return new ReaderView(Books.shacharit([PrayerFlags.SUNDAY, 0]));
}

const SHORT_PRESS_MS = 100;
const LONG_PRESS_MS_FOR_TESTS = 600;

(:test)
function holdingDownJumpsToTheNextSubheading(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    var expected = view.book.visible.closestTo(view.book.nextSubheadingAfter(0));
    delegate.onHoldReleased(WatchUi.KEY_DOWN, LONG_PRESS_MS_FOR_TESTS);
    Test.assertEqualMessage(view.topLine, expected, "line after holding down");
    return true;
}

(:test)
function holdingUpJumpsBackToTheStartOfThePreviousSubheading(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    delegate.onHoldReleased(WatchUi.KEY_DOWN, LONG_PRESS_MS_FOR_TESTS);
    var first = view.topLine;
    delegate.onHoldReleased(WatchUi.KEY_DOWN, LONG_PRESS_MS_FOR_TESTS);
    Test.assertMessage(view.topLine > first, "the second subheading is further down");
    delegate.onHoldReleased(WatchUi.KEY_UP, LONG_PRESS_MS_FOR_TESTS);
    Test.assertEqualMessage(view.topLine, first, "back to the first subheading");
    return true;
}

(:test)
function holdingUpInTheMiddleOfASubheadingGoesToItsStart(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    delegate.onHoldReleased(WatchUi.KEY_DOWN, LONG_PRESS_MS_FOR_TESTS);
    var start = view.topLine;
    view.scrollBy(2);
    delegate.onHoldReleased(WatchUi.KEY_UP, LONG_PRESS_MS_FOR_TESTS);
    Test.assertEqualMessage(view.topLine, start, "the start of the subheading");
    return true;
}

(:test)
function shortPressesOfDownAndUpScrollOneLineEach(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    delegate.onHoldReleased(WatchUi.KEY_DOWN, SHORT_PRESS_MS);
    delegate.onHoldReleased(WatchUi.KEY_DOWN, SHORT_PRESS_MS);
    var down = view.topLine;
    delegate.onHoldReleased(WatchUi.KEY_UP, SHORT_PRESS_MS);
    Test.assertMessage(down > 0, "scrolled down");
    Test.assertMessage(view.topLine < down, "scrolled up");
    return true;
}

(:test)
function holdingDownDuringTheAutomaticScrollOnlyChangesTheSpeed(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    view.setMode(ScrollMode.AUTO);
    var speed = view.autoIntervalMs;
    delegate.onHoldReleased(WatchUi.KEY_DOWN, LONG_PRESS_MS_FOR_TESTS);
    view.setMode(ScrollMode.LINES);
    Test.assertEqualMessage(view.topLine, 0, "stayed in place");
    Test.assertMessage(view.autoIntervalMs != speed, "speed changed");
    return true;
}

(:test)
function pressingStartStopsTheAutomaticScroll(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.setMode(ScrollMode.AUTO);
    delegate.onEnterReleased(100);
    Test.assertEqualMessage(view.mode, ScrollMode.LINES, "mode after start");
    view.setMode(ScrollMode.LINES);
    return true;
}

(:test)
function pressingStartOutsideTheAutomaticScrollStillJumpsToTheNextHeading(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    var expected = view.book.visible.closestTo(view.book.nextHeadingAfter(0));
    delegate.onEnterReleased(100);
    Test.assertEqualMessage(view.topLine, expected, "line after start");
    return true;
}
