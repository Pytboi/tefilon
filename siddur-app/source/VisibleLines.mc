import Toybox.Lang;

// Which lines of a book are shown today. The build writes runs of lines that depend on the day;
// here they become a short list of hidden ranges, so moving never has to load or read hidden text.
class VisibleLines {
    private var _starts as Array = [];
    private var _ends as Array = [];
    private var _lineCount as Number;

    function initialize(lineCount as Number, runs as Array, isMet as Array, showNotes as Boolean) {
        _lineCount = lineCount;
        var starts = runs[0] as Array;
        var ends = runs[1] as Array;
        var codes = runs[2] as Array;
        for (var i = 0; i < starts.size(); i++) {
            if (isHiddenCode(codes[i] as Number, isMet, showNotes)) {
                hide(starts[i] as Number, ends[i] as Number);
            }
        }
    }

    function isShown(line as Number) as Boolean {
        var range = lastRangeFrom(line);
        return range < 0 || line >= (_ends[range] as Number);
    }

    // The line itself when it is shown, otherwise the closest shown line after it, or before it at the end of the book.
    function closestTo(line as Number) as Number {
        var inside = line < 0 ? 0 : (line >= _lineCount ? _lineCount - 1 : line);
        var range = lastRangeFrom(inside);
        if (range < 0 || inside >= (_ends[range] as Number)) {
            return inside;
        }
        var after = _ends[range] as Number;
        return after < _lineCount ? after : (_starts[range] as Number) - 1;
    }

    // The same line when nothing is shown after it.
    function after(line as Number) as Number {
        var next = line + 1;
        var range = lastRangeFrom(next);
        if (range >= 0 && next < (_ends[range] as Number)) {
            next = _ends[range] as Number;
        }
        return next < _lineCount ? next : line;
    }

    // The same line when nothing is shown before it.
    function before(line as Number) as Number {
        var previous = line - 1;
        var range = lastRangeFrom(previous);
        if (range >= 0 && previous < (_ends[range] as Number)) {
            previous = (_starts[range] as Number) - 1;
        }
        return previous >= 0 ? previous : line;
    }

    function percentAt(line as Number) as Number {
        var last = countBefore(_lineCount) - 1;
        return last > 0 ? countBefore(line) * 100 / last : 0;
    }

    private function countBefore(line as Number) as Number {
        var count = line;
        for (var i = 0; i < _starts.size() && (_starts[i] as Number) < line; i++) {
            var end = _ends[i] as Number;
            count -= (end < line ? end : line) - (_starts[i] as Number);
        }
        return count;
    }

    private function isHiddenCode(code as Number, isMet as Array, showNotes as Boolean) as Boolean {
        var isNote = code % 2 == 1;
        var condition = code / 2 - 1;
        return (isNote && !showNotes) || (condition >= 0 && !(isMet[condition] as Boolean));
    }

    // Neighbouring ranges are joined, so the line after a range is always shown.
    private function hide(start as Number, end as Number) as Void {
        var last = _ends.size() - 1;
        if (last >= 0 && _ends[last] == start) {
            _ends[last] = end;
        } else {
            _starts.add(start);
            _ends.add(end);
        }
    }

    // The last range that starts at this line or before it, or -1.
    private function lastRangeFrom(line as Number) as Number {
        var low = 0;
        var high = _starts.size();
        while (low < high) {
            var middle = (low + high) / 2;
            if ((_starts[middle] as Number) <= line) {
                low = middle + 1;
            } else {
                high = middle;
            }
        }
        return low - 1;
    }
}
