import Toybox.Lang;
import Toybox.WatchUi;

module ZmanimScreen {
    // In the order of the day.
    const NAMES_IN_ORDER = [
        [Zmanim.ALOT, UiText.ZMAN_ALOT], [Zmanim.NETZ, UiText.ZMAN_NETZ], [Zmanim.SOF_ZMAN_SHEMA, UiText.ZMAN_SHEMA],
        [Zmanim.SOF_ZMAN_TEFILLA, UiText.ZMAN_TEFILLA], [Zmanim.CHATZOT, UiText.ZMAN_CHATZOT],
        [Zmanim.MINCHA_GEDOLA, UiText.ZMAN_MINCHA_GEDOLA], [Zmanim.PLAG, UiText.ZMAN_PLAG],
        [Zmanim.SHKIA, UiText.ZMAN_SHKIA], [Zmanim.TZEIT, UiText.ZMAN_TZEIT]
    ];

    function rows() as Array {
        var times = TodaysTimes.localMinutes(TodaysTimes.today());
        var result = [];
        for (var i = 0; i < NAMES_IN_ORDER.size(); i++) {
            result.add(row(i, times));
        }
        return result;
    }

    function row(position as Number, times as Array) as String {
        var entry = NAMES_IN_ORDER[position] as Array;
        return TodaysTimes.clockText(times[entry[0] as Number] as Float) + " " + (entry[1] as String);
    }

    function nextRow() as String {
        var date = TodaysTimes.today();
        var times = TodaysTimes.localMinutes(date);
        var position = nextPosition(TodaysTimes.nowMinutes(), times);
        return position >= 0 ? row(position, times) : row(0, TodaysTimes.localMinutes(TodaysTimes.daysAfter(date, 1)));
    }

    // -1 when all the zmanim of the day have passed.
    function nextPosition(minutes as Number, times as Array) as Number {
        for (var i = 0; i < NAMES_IN_ORDER.size(); i++) {
            var entry = NAMES_IN_ORDER[i] as Array;
            if ((times[entry[0] as Number] as Float) > minutes) {
                return i;
            }
        }
        return -1;
    }

    function sourceText() as String {
        return [UiText.PLACE_FOUND, UiText.PLACE_SAVED, UiText.PLACE_DEFAULT][PlaceLocation.source()];
    }
}

class ZmanimView extends ListPickerView {
    private var _request as PlaceRequest;

    function initialize() {
        ListPickerView.initialize(ZmanimScreen.rows(), 0);
        _request = new PlaceRequest(method(:refresh));
    }

    function onShow() as Void {
        _request.start();
        refresh();
    }

    function onHide() as Void {
        _request.stop();
    }

    function refresh() as Void {
        subtitles = [ZmanimScreen.sourceText()];
        if (_request.isSearching) {
            subtitles.add(UiText.PLACE_SEARCHING);
        }
        setTitles(ZmanimScreen.rows());
    }
}
