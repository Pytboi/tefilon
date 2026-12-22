import Toybox.Lang;
import Toybox.System;
import Toybox.WatchUi;

class ReaderDelegate extends WatchUi.BehaviorDelegate {
    const LONG_PRESS_MS = 500;
    private var _view as ReaderView;
    private var _pressedAt as Dictionary = {};

    function initialize(view as ReaderView) {
        BehaviorDelegate.initialize();
        _view = view;
    }

    function onNextPage() as Boolean {
        if (_view.mode == ScrollMode.AUTO) {
            _view.changeAutoSpeed(-_view.AUTO_STEP_MS);
        } else {
            _view.scrollBy(_view.scrollStep());
        }
        return true;
    }

    function onPreviousPage() as Boolean {
        if (_view.mode == ScrollMode.AUTO) {
            _view.changeAutoSpeed(_view.AUTO_STEP_MS);
        } else {
            _view.scrollBy(-_view.scrollStep());
        }
        return true;
    }

    function onKeyPressed(event as WatchUi.KeyEvent) as Boolean {
        var key = event.getKey();
        if (!isHandledKey(key)) {
            return false;
        }
        _pressedAt[key] = System.getTimer();
        return true;
    }

    function onKeyReleased(event as WatchUi.KeyEvent) as Boolean {
        var key = event.getKey();
        if (!isHandledKey(key) || _pressedAt[key] == null) {
            return false;
        }
        var heldMs = System.getTimer() - (_pressedAt[key] as Number);
        _pressedAt.remove(key);
        onHoldReleased(key, heldMs);
        return true;
    }

    private function isHandledKey(key as Number) as Boolean {
        return key == WatchUi.KEY_ENTER || key == WatchUi.KEY_DOWN || key == WatchUi.KEY_UP;
    }

    function onHoldReleased(key as Number, heldMs as Number) as Void {
        if (key == WatchUi.KEY_ENTER) {
            onEnterReleased(heldMs);
        } else if (key == WatchUi.KEY_DOWN) {
            onDownReleased(heldMs);
        } else {
            onUpReleased(heldMs);
        }
    }

    private function onDownReleased(heldMs as Number) as Void {
        if (heldMs >= LONG_PRESS_MS && _view.mode != ScrollMode.AUTO) {
            _view.jumpToNextSubheadingFrom(_view.topLine);
        } else {
            onNextPage();
        }
    }

    private function onUpReleased(heldMs as Number) as Void {
        if (heldMs >= LONG_PRESS_MS && _view.mode != ScrollMode.AUTO) {
            _view.jumpToPreviousSubheadingFrom(_view.topLine);
        } else {
            onPreviousPage();
        }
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
