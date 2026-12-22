import Toybox.Graphics;
import Toybox.Lang;
import Toybox.WatchUi;

class ListPickerView extends WatchUi.View {
    const ROW_HEIGHT = 36;
    const VISIBLE_ABOVE = 2;
    const SELECTED_Y = 86;
    const SUBTITLE_Y = 32;
    const SUBTITLE_HEIGHT = 22;

    var selected as Number;
    var subtitles as Array = [];
    private var _titles as Array;
    private var _font;
    private var _smallFont;

    function initialize(titles as Array, initial as Number) {
        View.initialize();
        _titles = titles;
        selected = initial;
    }

    function onLayout(dc as Graphics.Dc) as Void {
        _font = WatchUi.loadResource(Rez.Fonts.hebrew_large);
        _smallFont = WatchUi.loadResource(Rez.Fonts.hebrew_small);
    }

    function setTitles(titles as Array) as Void {
        _titles = titles;
        WatchUi.requestUpdate();
    }

    function move(step as Number) as Void {
        selected = (selected + step + _titles.size()) % _titles.size();
        WatchUi.requestUpdate();
    }

    function onUpdate(dc as Graphics.Dc) as Void {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        drawSubtitles(dc);
        dc.setColor(Graphics.COLOR_DK_BLUE, Graphics.COLOR_TRANSPARENT);
        dc.fillRectangle(0, SELECTED_Y - 3, 208, ROW_HEIGHT);
        for (var offset = -VISIBLE_ABOVE; offset <= VISIBLE_ABOVE; offset++) {
            drawRow(dc, selected + offset, SELECTED_Y + offset * ROW_HEIGHT);
        }
    }

    // The rows above the selected one take this place as soon as there are any.
    private function drawSubtitles(dc as Graphics.Dc) as Void {
        if (selected != 0) {
            return;
        }
        dc.setColor(Graphics.COLOR_LT_GRAY, Graphics.COLOR_TRANSPARENT);
        for (var i = 0; i < subtitles.size(); i++) {
            HebrewPainter.drawCentered(dc, _smallFont, GlyphMetrics.SMALL, subtitles[i] as String, SUBTITLE_Y + i * SUBTITLE_HEIGHT);
        }
    }

    private function drawRow(dc as Graphics.Dc, index as Number, y as Number) as Void {
        if (index < 0 || index >= _titles.size()) {
            return;
        }
        dc.setColor(index == selected ? Graphics.COLOR_WHITE : Graphics.COLOR_LT_GRAY, Graphics.COLOR_TRANSPARENT);
        HebrewPainter.drawCentered(dc, _font, GlyphMetrics.LARGE, _titles[index], y);
    }
}

class ListPickerDelegate extends WatchUi.BehaviorDelegate {
    private var _view as ListPickerView;
    private var _onChosen as Method;

    function initialize(view as ListPickerView, onChosen as Method) {
        BehaviorDelegate.initialize();
        _view = view;
        _onChosen = onChosen;
    }

    function onNextPage() as Boolean {
        _view.move(1);
        return true;
    }

    function onPreviousPage() as Boolean {
        _view.move(-1);
        return true;
    }

    function onSelect() as Boolean {
        WatchUi.popView(WatchUi.SLIDE_DOWN);
        _onChosen.invoke(_view.selected);
        return true;
    }
}

class ScrollListDelegate extends WatchUi.BehaviorDelegate {
    private var _view as ListPickerView;

    function initialize(view as ListPickerView) {
        BehaviorDelegate.initialize();
        _view = view;
    }

    function onNextPage() as Boolean {
        _view.move(1);
        return true;
    }

    function onPreviousPage() as Boolean {
        _view.move(-1);
        return true;
    }
}
