import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

module Settings {
    const PLACE_INDEX = 0;
    const JERUSALEM_INDEX = 1;
    const MOURNER_INDEX = 2;
    const NOTES_INDEX = 3;
    const SPEED_INDEX = 4;
    const HALLEL_INDEX = 5;
    const PUBLIC_FAST_INDEX = 6;
    const ALONE_INDEX = 7;
    const SPEED_STEPS_MS = [6000, 3000, 1500];
    const MEDIUM_SPEED = 1;

    function labels() as Array {
        return [
            PrayerDay.setting(PrayerDay.IN_ISRAEL_KEY, true) ? UiText.PLACE_ISRAEL : UiText.PLACE_ABROAD,
            PrayerDay.setting(PrayerDay.IN_JERUSALEM_KEY, false) ? UiText.JERUSALEM_YES : UiText.JERUSALEM_NO,
            PrayerDay.setting(PrayerDay.MOURNER_HOUSE_KEY, false) ? UiText.MOURNER_YES : UiText.MOURNER_NO,
            PrayerDay.setting(PrayerDay.SHOW_NOTES_KEY, true) ? UiText.NOTES_SHOWN : UiText.NOTES_HIDDEN,
            [UiText.SPEED_SLOW, UiText.SPEED_MEDIUM, UiText.SPEED_FAST][speedStep()],
            PrayerDay.setting(PrayerDay.ISRAEL_DAY_HALLEL_KEY, true) ? UiText.ISRAEL_HALLEL_YES : UiText.ISRAEL_HALLEL_NO,
            PrayerDay.setting(PrayerDay.PUBLIC_FAST_KEY, false) ? UiText.PUBLIC_FAST_YES : UiText.PUBLIC_FAST_NO,
            PrayerDay.setting(PrayerDay.PRAYING_ALONE_KEY, false) ? UiText.ALONE_YES : UiText.ALONE_NO
        ];
    }

    function toggle(index as Number) as Void {
        if (index == SPEED_INDEX) {
            Application.Storage.setValue(PrayerDay.SCROLL_SPEED_KEY, SPEED_STEPS_MS[(speedStep() + 1) % SPEED_STEPS_MS.size()]);
            return;
        }
        var key = keyAt(index);
        var fallback = index == PLACE_INDEX || index == NOTES_INDEX || index == HALLEL_INDEX;
        Application.Storage.setValue(key, !PrayerDay.setting(key, fallback));
    }

    function speedStep() as Number {
        var stored = PrayerDay.numberSetting(PrayerDay.SCROLL_SPEED_KEY, SPEED_STEPS_MS[MEDIUM_SPEED]);
        for (var i = 0; i < SPEED_STEPS_MS.size(); i++) {
            if (SPEED_STEPS_MS[i] == stored) {
                return i;
            }
        }
        return MEDIUM_SPEED;
    }

    function keyAt(index as Number) as String {
        switch (index) {
            case PLACE_INDEX:
                return PrayerDay.IN_ISRAEL_KEY;
            case JERUSALEM_INDEX:
                return PrayerDay.IN_JERUSALEM_KEY;
            case NOTES_INDEX:
                return PrayerDay.SHOW_NOTES_KEY;
            case HALLEL_INDEX:
                return PrayerDay.ISRAEL_DAY_HALLEL_KEY;
            case PUBLIC_FAST_INDEX:
                return PrayerDay.PUBLIC_FAST_KEY;
            case ALONE_INDEX:
                return PrayerDay.PRAYING_ALONE_KEY;
        }
        return PrayerDay.MOURNER_HOUSE_KEY;
    }
}

class SettingsDelegate extends WatchUi.BehaviorDelegate {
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

    function onSelect() as Boolean {
        Settings.toggle(_view.selected);
        _view.setTitles(Settings.labels());
        return true;
    }
}
