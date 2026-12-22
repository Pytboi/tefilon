import Toybox.Lang;
import Toybox.WatchUi;

class TextBook {
    var name as String;
    var flags as Number;
    var headingLines as Array = [];
    var headingTitles as Array = [];
    private var _subheadingLines as Array = [];
    private var _chunkIds as Array;
    private var _lineCount as Number;
    private var _chunkSize as Number;
    private var _loadedChunk as Number = -1;
    private var _lines as Array or Null = null;

    function initialize(bookName as String, chunkIds as Array, lineCount as Number, chunkSize as Number, headings as Array, dayFlags as Number) {
        name = bookName;
        flags = dayFlags;
        _chunkIds = chunkIds;
        _lineCount = lineCount;
        _chunkSize = chunkSize;
        keepVisibleHeadings(headings);
    }

    private function keepVisibleHeadings(headings as Array) as Void {
        var lines = headings[0] as Array;
        var titles = headings[1] as Array;
        var conditionIds = headings[2] as Array;
        for (var i = 0; i < lines.size(); i++) {
            var conditionId = conditionIds[i] as Number;
            if (conditionId < 0 || DayCondition.isMet(conditionId, flags)) {
                headingLines.add(lines[i]);
                headingTitles.add(titles[i]);
            }
        }
    }

    function keepVisibleSubheadings(table as Array) as Void {
        var lines = table[0] as Array;
        var conditionIds = table[1] as Array;
        for (var i = 0; i < lines.size(); i++) {
            var conditionId = conditionIds[i] as Number;
            if (conditionId < 0 || DayCondition.isMet(conditionId, flags)) {
                _subheadingLines.add(lines[i]);
            }
        }
    }

    function lineCount() as Number {
        return _lineCount;
    }

    function line(index as Number) as String {
        if (index < 0 || index >= _lineCount) {
            return "";
        }
        loadChunk(index / _chunkSize);
        return _lines[index % _chunkSize];
    }

    function headingIndexAt(lineIndex as Number) as Number {
        var found = -1;
        for (var i = 0; i < headingLines.size() && headingLines[i] <= lineIndex; i++) {
            found = i;
        }
        return found;
    }

    function nextHeadingAfter(lineIndex as Number) as Number {
        return firstAfter(headingLines, lineIndex, lineIndex);
    }

    function nextSubheadingAfter(lineIndex as Number) as Number {
        var heading = firstAfter(headingLines, lineIndex, _lineCount);
        var subheading = firstAfter(_subheadingLines, lineIndex, _lineCount);
        var next = heading < subheading ? heading : subheading;
        return next < _lineCount ? next : lineIndex;
    }

    private function firstAfter(lines as Array, lineIndex as Number, fallback as Number) as Number {
        for (var i = 0; i < lines.size(); i++) {
            if (lines[i] > lineIndex) {
                return lines[i];
            }
        }
        return fallback;
    }

    private function loadChunk(chunk as Number) as Void {
        if (chunk != _loadedChunk) {
            _lines = null;
            _lines = WatchUi.loadResource(_chunkIds[chunk]) as Array;
            _loadedChunk = chunk;
        }
    }
}

module Books {
    function withSubheadings(book as TextBook, tableId) as TextBook {
        book.keepVisibleSubheadings(WatchUi.loadResource(tableId) as Array);
        return book;
    }

    function musaf() as TextBook {
        return withSubheadings(new TextBook("mus", Mus.chunkIds(), Mus.lineCount(), Mus.chunkSize(), [Mus.headingLines(), Mus.headingTitles(), Mus.headingConditions()], PrayerDay.flags()), Mus.subheadingsId());
    }

    function mincha() as TextBook {
        return withSubheadings(new TextBook("minch", Minch.chunkIds(), Minch.lineCount(), Minch.chunkSize(), [Minch.headingLines(), Minch.headingTitles(), Minch.headingConditions()], PrayerDay.flags()), Minch.subheadingsId());
    }

    function arvit() as TextBook {
        return withSubheadings(new TextBook("arv", Arv.chunkIds(), Arv.lineCount(), Arv.chunkSize(), [Arv.headingLines(), Arv.headingTitles(), Arv.headingConditions()], PrayerDay.eveningFlags()), Arv.subheadingsId());
    }

    function shaatHadechak() as TextBook {
        return withSubheadings(new TextBook("dech", Dech.chunkIds(), Dech.lineCount(), Dech.chunkSize(), [Dech.headingLines(), Dech.headingTitles(), Dech.headingConditions()], PrayerDay.flags()), Dech.subheadingsId());
    }

    function shacharit() as TextBook {
        return withSubheadings(new TextBook("shac", Shac.chunkIds(), Shac.lineCount(), Shac.chunkSize(), [Shac.headingLines(), Shac.headingTitles(), Shac.headingConditions()], PrayerDay.flags()), Shac.subheadingsId());
    }

    function tehillim() as TextBook {
        return withSubheadings(new TextBook("teh", Teh.chunkIds(), Teh.lineCount(), Teh.chunkSize(), [Teh.headingLines(), Teh.headingTitles(), Teh.headingConditions()], PrayerDay.flags()), Teh.subheadingsId());
    }
}
