import Toybox.Lang;
import Toybox.WatchUi;

class TextBook {
    const EDGE_LINES = 12;
    var name as String;
    var style as ReaderStyle;
    var visible as VisibleLines;
    var keepsItsPlace as Boolean = false;
    var headingLines as Array = [];
    var headingTitles as Array = [];
    private var _subheadingLines as Array = [];
    private var _chunkIds as Array;
    private var _lineCount as Number;
    private var _chunkSize as Number;
    private var _loadedChunk as Number = -1;
    private var _text as String or Null = null;
    private var _starts as Array or Null = null;
    private var _lastLinesBefore as Array or Null = null;
    private var _firstLinesAfter as Array or Null = null;

    function initialize(bookName as String, chunks as Array, headings as Array, subheadings as Array, visibleLines as VisibleLines, readerStyle as ReaderStyle) {
        name = bookName;
        style = readerStyle;
        visible = visibleLines;
        _chunkIds = chunks[0] as Array;
        _lineCount = chunks[1] as Number;
        _chunkSize = chunks[2] as Number;
        keepShownHeadings(headings[0] as Array, headings[1] as Array);
        keepShownSubheadings(subheadings);
    }

    private function keepShownHeadings(lines as Array, titles as Array) as Void {
        for (var i = 0; i < lines.size(); i++) {
            if (visible.isShown(lines[i] as Number)) {
                headingLines.add(lines[i]);
                headingTitles.add(titles[i]);
            }
        }
    }

    private function keepShownSubheadings(lines as Array) as Void {
        for (var i = 0; i < lines.size(); i++) {
            if (visible.isShown(lines[i] as Number)) {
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
        var chunk = index / _chunkSize;
        var position = index % _chunkSize;
        if (chunk == _loadedChunk - 1 && _lastLinesBefore != null && position >= _chunkSize - EDGE_LINES) {
            return (_lastLinesBefore as Array)[position - (_chunkSize - EDGE_LINES)];
        }
        if (chunk == _loadedChunk + 1 && _firstLinesAfter != null && position < EDGE_LINES) {
            return (_firstLinesAfter as Array)[position];
        }
        loadChunk(chunk);
        return lineAt(position);
    }

    private function lineAt(position as Number) as String {
        var starts = _starts as Array;
        return (_text as String).substring(starts[position] as Number, starts[position + 1] as Number) as String;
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

    function previousSubheadingBefore(lineIndex as Number) as Number {
        var heading = lastBefore(headingLines, lineIndex);
        var subheading = lastBefore(_subheadingLines, lineIndex);
        return heading > subheading ? heading : subheading;
    }

    private function lastBefore(lines as Array, lineIndex as Number) as Number {
        var found = -1;
        for (var i = 0; i < lines.size() && (lines[i] as Number) < lineIndex; i++) {
            found = lines[i] as Number;
        }
        return found < 0 ? lineIndex : found;
    }

    private function firstAfter(lines as Array, lineIndex as Number, fallback as Number) as Number {
        for (var i = 0; i < lines.size(); i++) {
            if (lines[i] > lineIndex) {
                return lines[i];
            }
        }
        return fallback;
    }

    // Only one chunk stays loaded. The lines of the chunk left behind that a page can still show stay as well, so a page that crosses from one chunk to the next does not load them again on every draw.
    private function loadChunk(chunk as Number) as Void {
        if (chunk == _loadedChunk) {
            return;
        }
        keepEdgeOfTheChunkLeft(chunk);
        _text = null;
        _starts = null;
        var loaded = WatchUi.loadResource(_chunkIds[chunk]) as Array;
        _text = loaded[0] as String;
        _starts = loaded[1] as Array;
        _loadedChunk = chunk;
    }

    private function keepEdgeOfTheChunkLeft(next as Number) as Void {
        _lastLinesBefore = null;
        _firstLinesAfter = null;
        if (_starts == null) {
            return;
        }
        var count = (_starts as Array).size() - 1;
        if (next == _loadedChunk + 1 && count >= EDGE_LINES) {
            _lastLinesBefore = linesFrom(count - EDGE_LINES, count);
        } else if (next == _loadedChunk - 1) {
            _firstLinesAfter = linesFrom(0, count < EDGE_LINES ? count : EDGE_LINES);
        }
    }

    private function linesFrom(first as Number, end as Number) as Array {
        var lines = [];
        for (var position = first; position < end; position++) {
            lines.add(lineAt(position));
        }
        return lines;
    }
}

module Books {
    function open(name as String, chunks as Array, headings as Array, subheadingsId, visibilityId, day as Array, style as ReaderStyle) as TextBook {
        var showNotes = PrayerDay.setting(PrayerDay.SHOW_NOTES_KEY, true);
        var isMet = DayCondition.table(day[0] as Number, day[1] as Number);
        var visible = new VisibleLines(chunks[1] as Number, WatchUi.loadResource(visibilityId) as Array, isMet, showNotes);
        return new TextBook(name, chunks, headings, WatchUi.loadResource(subheadingsId) as Array, visible, style);
    }

    function shacharit(day as Array) as TextBook {
        return open("shac", [Shac.chunkIds(), Shac.lineCount(), Shac.chunkSize()], [Shac.headingLines(), Shac.headingTitles()], Shac.subheadingsId(), Shac.visibilityId(), day, ReaderStyle.prayer());
    }

    function musaf(day as Array) as TextBook {
        return open("mus", [Mus.chunkIds(), Mus.lineCount(), Mus.chunkSize()], [Mus.headingLines(), Mus.headingTitles()], Mus.subheadingsId(), Mus.visibilityId(), day, ReaderStyle.prayer());
    }

    function mincha(day as Array) as TextBook {
        return open("minch", [Minch.chunkIds(), Minch.lineCount(), Minch.chunkSize()], [Minch.headingLines(), Minch.headingTitles()], Minch.subheadingsId(), Minch.visibilityId(), day, ReaderStyle.prayer());
    }

    function arvit(day as Array) as TextBook {
        return open("arv", [Arv.chunkIds(), Arv.lineCount(), Arv.chunkSize()], [Arv.headingLines(), Arv.headingTitles()], Arv.subheadingsId(), Arv.visibilityId(), day, ReaderStyle.prayer());
    }

    function blessings(day as Array) as TextBook {
        return open("brach", [Brach.chunkIds(), Brach.lineCount(), Brach.chunkSize()], [Brach.headingLines(), Brach.headingTitles()], Brach.subheadingsId(), Brach.visibilityId(), day, ReaderStyle.prayer());
    }

    function shaatHadechak(day as Array) as TextBook {
        return open("dech", [Dech.chunkIds(), Dech.lineCount(), Dech.chunkSize()], [Dech.headingLines(), Dech.headingTitles()], Dech.subheadingsId(), Dech.visibilityId(), day, ReaderStyle.prayer());
    }

    function tehillim(day as Array) as TextBook {
        var book = open("teh", [Teh.chunkIds(), Teh.lineCount(), Teh.chunkSize()], [Teh.headingLines(), Teh.headingTitles()], Teh.subheadingsId(), Teh.visibilityId(), day, ReaderStyle.regular());
        book.keepsItsPlace = true;
        return book;
    }
}
