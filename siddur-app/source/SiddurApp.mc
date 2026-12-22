import Toybox.Application;
import Toybox.Lang;
import Toybox.Time;
import Toybox.WatchUi;

class SiddurApp extends Application.AppBase {
    function todaysHebrewDate() as String {
        var today = Time.Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        var date = HebrewDate.fromGregorian(today.year, today.month, today.day);
        return HebrewLabels.dateLine(date[0] as Number, date[1] as Number, date[2] as Number);
    }

    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() {
        var home = new ListPickerView([UiText.SHACHARIT, UiText.MUSAF, UiText.MINCHA, UiText.ARVIT, UiText.TEHILLIM, UiText.SHAAT_HADECHAK, UiText.ZMANIM, UiText.SETTINGS], 0);
        home.subtitle = todaysHebrewDate();
        return [home, new HomeDelegate(home)];
    }
}

class HomeDelegate extends ListPickerDelegate {
    const ZMANIM_INDEX = 6;
    const SETTINGS_INDEX = 7;
    private var _home as ListPickerView;

    function initialize(view as ListPickerView) {
        ListPickerDelegate.initialize(view, method(:onBookChosen));
        _home = view;
    }

    function onSelect() as Boolean {
        onBookChosen(_home.selected);
        return true;
    }

    function onBookChosen(index as Number) as Void {
        if (index == SETTINGS_INDEX) {
            openSettings();
            return;
        }
        if (index == ZMANIM_INDEX) {
            openZmanim();
            return;
        }
        var book = bookAt(index);
        var reader = new ReaderView(book, null);
        WatchUi.pushView(reader, new ReaderDelegate(reader), WatchUi.SLIDE_LEFT);
    }

    private function openZmanim() as Void {
        var view = new ListPickerView(ZmanimScreen.rows(), 0);
        WatchUi.pushView(view, new ScrollListDelegate(view), WatchUi.SLIDE_LEFT);
    }

    private function openSettings() as Void {
        var view = new ListPickerView(Settings.labels(), 0);
        WatchUi.pushView(view, new SettingsDelegate(view), WatchUi.SLIDE_LEFT);
    }

    private function bookAt(index as Number) as TextBook {
        switch (index) {
            case 0:
                return Books.shacharit();
            case 1:
                return Books.musaf();
            case 2:
                return Books.mincha();
            case 3:
                return Books.arvit();
            case 4:
                return Books.tehillim();
        }
        return Books.shaatHadechak();
    }
}
