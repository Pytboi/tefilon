import Toybox.Lang;
import Toybox.System;
import Toybox.Test;
import Toybox.WatchUi;

const PAGE_LINES = 8;
const FLAGS_OF_A_BUSY_DAY = PrayerFlags.ROSH_CHODESH | PrayerFlags.CHANUKAH | PrayerFlags.PUBLIC_FAST | PrayerFlags.NO_TACHANUN;

function readEveryPage(book as TextBook, logger as Test.Logger, name as String) as Number {
    var lowest = System.getSystemStats().freeMemory;
    for (var line = 0; line < book.lineCount(); line += 1) {
        book.line(line);
        book.line(line + PAGE_LINES);
        var free = System.getSystemStats().freeMemory;
        lowest = free < lowest ? free : lowest;
    }
    logger.debug(name + " lowest free memory " + lowest);
    return lowest;
}

function withTheReaderFontsLoaded() as Array {
    return [Fonts.large(), Fonts.small(), Fonts.largeMetrics(), Fonts.smallMetrics(), WatchUi.loadResource(Rez.Fonts.hebrew_prayer), GlyphMetrics.prayer()];
}

(:test)
function shacharitCanBeReadFromStartToEnd(logger as Test.Logger) as Boolean {
    var fonts = withTheReaderFontsLoaded();
    readEveryPage(Books.shacharit([FLAGS_OF_A_BUSY_DAY, 0]), logger, "shacharit");
    return fonts.size() > 0;
}

(:test)
function minchaAndArvitCanBeReadFromStartToEnd(logger as Test.Logger) as Boolean {
    var fonts = withTheReaderFontsLoaded();
    readEveryPage(Books.mincha([FLAGS_OF_A_BUSY_DAY, 0]), logger, "mincha");
    readEveryPage(Books.arvit([FLAGS_OF_A_BUSY_DAY, 0]), logger, "arvit");
    return fonts.size() > 0;
}

(:test)
function tehillimAndTheBlessingsCanBeReadFromStartToEnd(logger as Test.Logger) as Boolean {
    var fonts = withTheReaderFontsLoaded();
    readEveryPage(Books.tehillim([FLAGS_OF_A_BUSY_DAY, 0]), logger, "tehillim");
    readEveryPage(Books.blessings([FLAGS_OF_A_BUSY_DAY, 0]), logger, "blessings");
    return fonts.size() > 0;
}
