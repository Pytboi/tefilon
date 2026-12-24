import Toybox.Lang;
import Toybox.WatchUi;
import Toybox.Test;

function readerOfShacharit() as ReaderView {
    return new ReaderView(Books.shacharit([PrayerFlags.SUNDAY, 0]));
}

(:test)
function pressingDownTwiceQuicklyJumpsToTheNextSubheading(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    var expected = view.book.visible.closestTo(view.book.nextSubheadingAfter(0));
    delegate.onNextPage();
    delegate.onNextPage();
    Test.assertEqualMessage(view.topLine, expected, "line after a double press of down");
    return true;
}

(:test)
function pressingUpTwiceQuicklyJumpsBackToTheStartOfThePreviousSubheading(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    view.jumpToNextSubheadingFrom(0);
    var first = view.topLine;
    view.jumpToNextSubheadingFrom(first);
    Test.assertMessage(view.topLine > first, "the second subheading is further down");
    delegate.onPreviousPage();
    delegate.onPreviousPage();
    Test.assertEqualMessage(view.topLine, first, "back to the first subheading");
    return true;
}

(:test)
function pressingUpTwiceInTheMiddleOfASubheadingGoesToItsStart(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    view.jumpToNextSubheadingFrom(0);
    var start = view.topLine;
    view.scrollBy(3);
    delegate.onPreviousPage();
    delegate.onPreviousPage();
    Test.assertEqualMessage(view.topLine, start, "the start of the subheading");
    return true;
}

(:test)
function aSinglePressOfDownOrUpScrollsOneLine(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    delegate.onNextPage();
    var down = view.topLine;
    Test.assertMessage(down > 0, "scrolled down");
    view.scrollBy(5);
    var before = view.topLine;
    delegate.onPreviousPage();
    Test.assertMessage(view.topLine < before, "scrolled up");
    return true;
}

(:test)
function pressingDownThenUpDoesNotCountAsADoublePress(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    delegate.onNextPage();
    delegate.onPreviousPage();
    Test.assertEqualMessage(view.topLine, 0, "one line down and one line up");
    return true;
}

(:test)
function pressingDownTwiceDuringTheAutomaticScrollOnlyChangesTheSpeed(logger as Test.Logger) as Boolean {
    var view = readerOfShacharit();
    var delegate = new ReaderDelegate(view);
    view.jumpTo(0);
    view.setMode(ScrollMode.AUTO);
    var speed = view.autoIntervalMs;
    delegate.onNextPage();
    delegate.onNextPage();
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
