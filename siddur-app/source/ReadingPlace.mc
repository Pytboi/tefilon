import Toybox.Application;
import Toybox.Lang;

// Where the reader stopped in a book. A prayer starts again on a new day, and when an update changed its text.
module ReadingPlace {
    const KEY_PREFIX = "pos_";

    function load(book as TextBook) as Number {
        var stored = Application.Storage.getValue(KEY_PREFIX + book.name);
        return lineFrom(stored, book.keepsItsPlace, today(), book.lineCount());
    }

    function save(book as TextBook, line as Number) as Void {
        Application.Storage.setValue(KEY_PREFIX + book.name, [line, today(), book.lineCount()]);
    }

    function forget(book as TextBook) as Void {
        Application.Storage.deleteValue(KEY_PREFIX + book.name);
    }

    // The reading day ends at dawn, so arvit after midnight goes on from the same place.
    function today() as Number {
        return TodaysTimes.fixedDay(TodaysTimes.eveningDate());
    }

    function lineFrom(stored, keepsItsPlace as Boolean, day as Number, lineCount as Number) as Number {
        if (stored instanceof Array && stored.size() == 3) {
            var isCurrent = keepsItsPlace || (stored[1] == day && stored[2] == lineCount);
            return isCurrent ? stored[0] as Number : 0;
        }
        return keepsItsPlace && stored instanceof Number ? stored : 0;
    }
}
