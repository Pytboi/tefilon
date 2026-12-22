import Toybox.Lang;
import Toybox.WatchUi;

module HomeMenu {
    const SHACHARIT = 0;
    const MUSAF = 1;
    const MINCHA = 2;
    const ARVIT = 3;
    const BLESSINGS = 4;
    const TEHILLIM = 5;
    const SHAAT_HADECHAK = 6;
    const ZMANIM = 7;
    const SETTINGS = 8;
    const TITLES = [
        UiText.SHACHARIT, UiText.MUSAF, UiText.MINCHA, UiText.ARVIT, UiText.BLESSINGS,
        UiText.TEHILLIM, UiText.SHAAT_HADECHAK, UiText.ZMANIM, UiText.SETTINGS
    ];
    const DAYS_WITH_MUSAF = PrayerFlags.ROSH_CHODESH | PrayerFlags.CHOL_HAMOED_PESACH | PrayerFlags.CHOL_HAMOED_SUKKOT;

    // The prayer of this time of day comes first.
    function entries(suggested as Number, flags as Number) as Array {
        var result = [suggested];
        for (var id = 0; id < TITLES.size(); id++) {
            var isOffered = id != MUSAF || hasMusaf(flags);
            if (id != suggested && isOffered) {
                result.add(id);
            }
        }
        return result;
    }

    function hasMusaf(flags as Number) as Boolean {
        return (flags & DAYS_WITH_MUSAF) != 0;
    }

    function prayerAt(minutes as Number, times as Array) as Number {
        if (TodaysTimes.isBeforeDawn(minutes, times) || minutes >= (times[Zmanim.SHKIA] as Float)) {
            return ARVIT;
        }
        return minutes < (times[Zmanim.CHATZOT] as Float) ? SHACHARIT : MINCHA;
    }

    function titlesOf(ids as Array) as Array {
        var titles = [];
        for (var i = 0; i < ids.size(); i++) {
            titles.add(TITLES[ids[i] as Number]);
        }
        return titles;
    }
}

class HomeView extends ListPickerView {
    private var _entries as Array;
    private var _request as PlaceRequest;

    function initialize() {
        ListPickerView.initialize([], 0);
        _entries = currentEntries();
        _request = new PlaceRequest(method(:refresh));
    }

    function onShow() as Void {
        if (PlaceLocation.source() == PlaceLocation.FROM_DEFAULT) {
            _request.start();
        }
        refresh();
    }

    function onHide() as Void {
        _request.stop();
    }

    function chosen() as Number {
        return _entries[selected] as Number;
    }

    // The top entry follows the time of day. Any other choice stays selected when the order changes.
    function refresh() as Void {
        var before = chosen();
        _entries = currentEntries();
        var position = selected == 0 ? 0 : _entries.indexOf(before);
        selected = position < 0 ? 0 : position;
        subtitles = [todaysHebrewDate(), ZmanimScreen.nextRow()];
        setTitles(HomeMenu.titlesOf(_entries));
    }

    private function currentEntries() as Array {
        var times = TodaysTimes.localMinutes(TodaysTimes.today());
        return HomeMenu.entries(HomeMenu.prayerAt(TodaysTimes.nowMinutes(), times), PrayerDay.flags());
    }

    private function todaysHebrewDate() as String {
        var day = TodaysTimes.hebrewDayDate();
        var date = HebrewDate.fromGregorian(day[0] as Number, day[1] as Number, day[2] as Number);
        return HebrewLabels.dateLine(date[0] as Number, date[1] as Number, date[2] as Number);
    }
}

class HomeDelegate extends ScrollListDelegate {
    private var _home as HomeView;

    function initialize(view as HomeView) {
        ScrollListDelegate.initialize(view);
        _home = view;
    }

    function onSelect() as Boolean {
        try {
            open(_home.chosen());
        } catch (error) {
            SafeReturn.report(error);
            _home.refresh();
        }
        return true;
    }

    private function open(id as Number) as Void {
        if (id == HomeMenu.MUSAF && !HomeMenu.hasMusaf(PrayerDay.flags())) {
            _home.refresh();
        } else if (id == HomeMenu.SETTINGS) {
            var settings = new ListPickerView(Settings.labels(), 0);
            WatchUi.pushView(settings, new SettingsDelegate(settings), WatchUi.SLIDE_LEFT);
        } else if (id == HomeMenu.ZMANIM) {
            var zmanim = new ZmanimView();
            WatchUi.pushView(zmanim, new ScrollListDelegate(zmanim), WatchUi.SLIDE_LEFT);
        } else {
            var reader = new ReaderView(bookOf(id));
            WatchUi.pushView(reader, new ReaderDelegate(reader), WatchUi.SLIDE_LEFT);
        }
    }

    private function bookOf(id as Number) as TextBook {
        switch (id) {
            case HomeMenu.SHACHARIT:
                return Books.shacharit(PrayerDay.daytime());
            case HomeMenu.MUSAF:
                return Books.musaf(PrayerDay.daytime());
            case HomeMenu.MINCHA:
                return Books.mincha(PrayerDay.daytime());
            case HomeMenu.ARVIT:
                return Books.arvit(PrayerDay.evening());
            case HomeMenu.BLESSINGS:
                return Books.blessings(PrayerDay.hebrewDay());
            case HomeMenu.TEHILLIM:
                return Books.tehillim(PrayerDay.daytime());
        }
        return Books.shaatHadechak(PrayerDay.daytime());
    }
}
