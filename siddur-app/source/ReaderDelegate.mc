import Toybox.Lang;
import Toybox.System;
import Toybox.WatchUi;

class ReaderDelegate extends WatchUi.BehaviorDelegate {
    const LONG_PRESS_MS = 500;
    const DOUBLE_PRESS_MS = 600;
    private var _view as ReaderView;
    private var _enterPressedAt as Number or Null = null;
    private var _lastScrollKey as Number = 0;
    private var _lastScrollAt as Number or Null = null;
    private var _lineBeforeLastScroll as Number = 0;

    function initialize(view as ReaderView) {
        BehaviorDelegate.initialize();
        _view = view;
    }

    function onNextPage() as Boolean {
        if (_view.mode == ScrollMode.AUTO) {
            _view.changeAutoSpeed(-_view.AUTO_STEP_MS);
        } else if (isSecondPressOf(WatchUi.KEY_DOWN)) {
            _view.jumpToNextSubheadingFrom(_lineBeforeLastScroll);
        } else {
            rememberScrollOf(WatchUi.KEY_DOWN);
            _view.scrollBy(_view.scrollStep());
        }
        return true;
    }

    function onPreviousPage() as Boolean {
        if (_view.mode == ScrollMode.AUTO) {
            _view.changeAutoSpeed(_view.AUTO_STEP_MS);
        } else if (isSecondPressOf(WatchUi.KEY_UP)) {
            _view.jumpToPreviousSubheadingFrom(_lineBeforeLastScroll);
        } else {
            rememberScrollOf(WatchUi.KEY_UP);
            _view.scrollBy(-_view.scrollStep());
        }
        return true;
    }

    private function isSecondPressOf(key as Number) as Boolean {
        var isSecond = _lastScrollAt != null && _lastScrollKey == key && System.getTimer() - (_lastScrollAt as Number) <= DOUBLE_PRESS_MS;
        if (isSecond) {
            _lastScrollAt = null;
        }
        return isSecond;
    }

    private function rememberScrollOf(key as Number) as Void {
        _lastScrollKey = key;
        _lastScrollAt = System.getTimer();
        _lineBeforeLastScroll = _view.topLine;
    }

    function onKeyPressed(event as WatchUi.KeyEvent) as Boolean {
        if (event.getKey() == WatchUi.KEY_ENTER) {
            _enterPressedAt = System.getTimer();
            return true;
        }
        return false;
    }

    function onKeyReleased(event as WatchUi.KeyEvent) as Boolean {
        if (event.getKey() != WatchUi.KEY_ENTER || _enterPressedAt == null) {
            return false;
        }
        var heldMs = System.getTimer() - (_enterPressedAt as Number);
        _enterPressedAt = null;
        onEnterReleased(heldMs);
        return true;
    }

    function onEnterReleased(heldMs as Number) as Void {
        if (heldMs >= LONG_PRESS_MS) {
            openHeadings();
        } else if (_view.mode == ScrollMode.AUTO) {
            _view.setMode(ScrollMode.LINES);
        } else {
            _view.jumpToNextHeading();
        }
    }

    function onSelect() as Boolean {
        return true;
    }

    function onMenu() as Boolean {
        var labels = [UiText.HEADINGS, UiText.SCROLL_LINES, UiText.SCROLL_PAGES, UiText.SCROLL_AUTO];
        var picker = new ListPickerView(labels, 0);
        WatchUi.pushView(picker, new ListPickerDelegate(picker, method(:onOptionChosen)), WatchUi.SLIDE_UP);
        return true;
    }

    function onBack() as Boolean {
        if (_view.mode == ScrollMode.AUTO) {
            _view.setMode(ScrollMode.LINES);
            return true;
        }
        return false;
    }

    function onOptionChosen(index as Number) as Void {
        if (index == 0) {
            openHeadings();
        } else {
            _view.setMode(index - 1);
        }
    }

    function onHeadingChosen(index as Number) as Void {
        _view.jumpTo(_view.book.headingLines[index]);
    }

    private function openHeadings() as Void {
        var current = _view.book.headingIndexAt(_view.topLine);
        var picker = new ListPickerView(_view.book.headingTitles, current >= 0 ? current : 0);
        WatchUi.pushView(picker, new ListPickerDelegate(picker, method(:onHeadingChosen)), WatchUi.SLIDE_UP);
    }
}
