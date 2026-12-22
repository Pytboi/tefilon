import Toybox.Lang;
import Toybox.WatchUi;

class TextBook {
    var name as String;
    var flags as Number;
    var headingLines as Array = [];
    var headingTitles as Array = [];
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
        for (var i = 0; i < headingLines.size(); i++) {
            if (headingLines[i] > lineIndex) {
                return headingLines[i];
            }
        }
        return lineIndex;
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
    function musaf() as TextBook {
        return new TextBook("mus", Mus.chunkIds(), Mus.lineCount(), Mus.chunkSize(), [Mus.headingLines(), Mus.headingTitles(), Mus.headingConditions()], PrayerDay.flags());
    }

    function mincha() as TextBook {
        return new TextBook("minch", Minch.chunkIds(), Minch.lineCount(), Minch.chunkSize(), [Minch.headingLines(), Minch.headingTitles(), Minch.headingConditions()], PrayerDay.flags());
    }

    function arvit() as TextBook {
        return new TextBook("arv", Arv.chunkIds(), Arv.lineCount(), Arv.chunkSize(), [Arv.headingLines(), Arv.headingTitles(), Arv.headingConditions()], PrayerDay.eveningFlags());
    }

    function shaatHadechak() as TextBook {
        return new TextBook("dech", Dech.chunkIds(), Dech.lineCount(), Dech.chunkSize(), [Dech.headingLines(), Dech.headingTitles(), Dech.headingConditions()], PrayerDay.flags());
    }

    function shacharit() as TextBook {
        return new TextBook("shac", Shac.chunkIds(), Shac.lineCount(), Shac.chunkSize(), [Shac.headingLines(), Shac.headingTitles(), Shac.headingConditions()], PrayerDay.flags());
    }

    function tehillim() as TextBook {
        return new TextBook("teh", Teh.chunkIds(), Teh.lineCount(), Teh.chunkSize(), [Teh.headingLines(), Teh.headingTitles(), Teh.headingConditions()], PrayerDay.flags());
    }
}
