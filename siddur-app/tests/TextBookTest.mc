import Toybox.Lang;
import Toybox.Test;

const ALL_SHACHARIT_HEADINGS = 26;
const ALL_DAYS_WITHOUT_TACHANUN = PrayerFlags.NO_TACHANUN;

function shacharitFor(flags as Number) as TextBook {
    return Books.shacharit([flags, 0]);
}

function musafFor(flags as Number) as TextBook {
    return Books.musaf([flags, 0]);
}

(:test)
function anOrdinarySundayHasNeitherHallelNorTheTorahReadingNorThePartAfterTheAmida(logger as Test.Logger) as Boolean {
    var book = shacharitFor(PrayerFlags.SUNDAY);
    Test.assertEqualMessage(book.headingTitles.size(), ALL_SHACHARIT_HEADINGS - 6, "Sunday");
    return true;
}

(:test)
function anOrdinaryMondayAddsTheTorahReading(logger as Test.Logger) as Boolean {
    var book = shacharitFor(PrayerFlags.MONDAY);
    Test.assertEqualMessage(book.headingTitles.size(), ALL_SHACHARIT_HEADINGS - 5, "Monday");
    return true;
}

(:test)
function roshChodeshOnAWednesdayHasHallelButNoVidui(logger as Test.Logger) as Boolean {
    var book = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.ROSH_CHODESH | ALL_DAYS_WITHOUT_TACHANUN);
    Test.assertEqualMessage(book.headingTitles.size(), ALL_SHACHARIT_HEADINGS - 6, "Rosh Chodesh without the vidui, kaveh and alenu");
    return true;
}

(:test)
function cholHamoedSukkotAlsoLeavesTheSongOfTheDayForAfterMusaf(logger as Test.Logger) as Boolean {
    var book = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.CHOL_HAMOED_SUKKOT | ALL_DAYS_WITHOUT_TACHANUN);
    Test.assertEqualMessage(book.headingTitles.size(), ALL_SHACHARIT_HEADINGS - 7, "Chol Hamoed");
    return true;
}

(:test)
function chanukahHasHallelAndKeepsTheClosingPrayersInShacharit(logger as Test.Logger) as Boolean {
    var book = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.CHANUKAH | ALL_DAYS_WITHOUT_TACHANUN);
    Test.assertEqualMessage(book.headingTitles.size(), ALL_SHACHARIT_HEADINGS - 4, "Chanukah without the vidui, the state prayer and Yom Hashoah");
    return true;
}

(:test)
function onAnOrdinaryDayTheMusafBookOnlySaysThereIsNoMusaf(logger as Test.Logger) as Boolean {
    var book = musafFor(PrayerFlags.SUNDAY);
    Test.assertEqualMessage(book.headingTitles.size(), 1, "Sunday");
    return true;
}

(:test)
function roshChodeshMusafHasItsAmidaThePsalmAndTheClosingPrayers(logger as Test.Logger) as Boolean {
    var book = musafFor(PrayerFlags.WEDNESDAY | PrayerFlags.ROSH_CHODESH | ALL_DAYS_WITHOUT_TACHANUN);
    Test.assertEqualMessage(book.headingTitles.size(), 7, "Rosh Chodesh");
    return true;
}

(:test)
function cholHamoedMusafHasItsAmidaTheSongOfTheDayAndTheClosingPrayers(logger as Test.Logger) as Boolean {
    var pesach = musafFor(PrayerFlags.WEDNESDAY | PrayerFlags.CHOL_HAMOED_PESACH | ALL_DAYS_WITHOUT_TACHANUN);
    var sukkot = musafFor(PrayerFlags.WEDNESDAY | PrayerFlags.CHOL_HAMOED_SUKKOT | ALL_DAYS_WITHOUT_TACHANUN);
    Test.assertEqualMessage(pesach.headingTitles.size(), 6, "Pesach");
    Test.assertEqualMessage(sukkot.headingTitles.size(), 6, "Sukkot");
    return true;
}

(:test)
function independenceDayAddsHallelAndThePrayerForTheStateToShacharit(logger as Test.Logger) as Boolean {
    var plain = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.NO_TACHANUN | PrayerFlags.MORID_HATAL);
    var celebrated = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.NO_TACHANUN | PrayerFlags.MORID_HATAL | PrayerFlags.ISRAEL_DAY | PrayerFlags.ISRAEL_DAY_HALLEL);
    Test.assertEqualMessage(celebrated.headingTitles.size(), plain.headingTitles.size() + 2, "Hallel and the state prayer");
    return true;
}

(:test)
function independenceDayWithoutTheHallelSettingKeepsOnlyThePrayerForTheState(logger as Test.Logger) as Boolean {
    var plain = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.NO_TACHANUN);
    var withoutHallel = shacharitFor(PrayerFlags.WEDNESDAY | PrayerFlags.NO_TACHANUN | PrayerFlags.ISRAEL_DAY);
    Test.assertEqualMessage(withoutHallel.headingTitles.size(), plain.headingTitles.size() + 1, "state prayer only");
    return true;
}

(:test)
function yomHashoahAddsItsOwnSectionToShacharit(logger as Test.Logger) as Boolean {
    var plain = shacharitFor(PrayerFlags.TUESDAY | PrayerFlags.NO_TACHANUN);
    var remembered = shacharitFor(PrayerFlags.TUESDAY | PrayerFlags.NO_TACHANUN | PrayerFlags.YOM_HASHOAH);
    Test.assertEqualMessage(remembered.headingTitles.size(), plain.headingTitles.size() + 1, "Yom Hashoah");
    return true;
}

(:test)
function aPublicFastAddsItsTorahReadingAndAvinuMalkeinuToShacharit(logger as Test.Logger) as Boolean {
    var plain = shacharitFor(PrayerFlags.TUESDAY);
    var fast = shacharitFor(PrayerFlags.TUESDAY | PrayerFlags.PUBLIC_FAST | PrayerFlags.FAST_ESTHER);
    Test.assertEqualMessage(fast.headingTitles.size(), plain.headingTitles.size() + 3, "Torah reading prayers, fast torah reading and the part after the amida");
    return true;
}

(:test)
function prayingAloneLeavesOutTheRepetitionAndTheTorahReading(logger as Test.Logger) as Boolean {
    var together = shacharitFor(PrayerFlags.MONDAY);
    var alone = shacharitFor(PrayerFlags.MONDAY | PrayerFlags.PRAYING_ALONE);
    Test.assertEqualMessage(alone.headingTitles.size(), together.headingTitles.size() - 2, "praying alone");
    return true;
}

(:test)
function theOmerSectionIsOnlyInArvitOfTheNightsOfTheOmer(logger as Test.Logger) as Boolean {
    var plain = Books.arvit([PrayerFlags.SUNDAY, 0]);
    var counted = Books.arvit([PrayerFlags.SUNDAY, 33]);
    Test.assertEqualMessage(counted.headingTitles.size(), plain.headingTitles.size() + 1, "one more heading");
    return true;
}

(:test)
function eachNightOfTheOmerMeetsItsOwnConditionAndTheGeneralOne(logger as Test.Logger) as Boolean {
    Test.assertMessage(DayCondition.isNightMet(0, 0), "no requirement");
    Test.assertMessage(DayCondition.isNightMet(5, 5), "its own night");
    Test.assertMessage(!DayCondition.isNightMet(5, 6), "another night");
    Test.assertMessage(DayCondition.isNightMet(-1, 49), "any night");
    Test.assertMessage(!DayCondition.isNightMet(-1, 0), "not in the omer");
    return true;
}

// Lines 2 to 4 need a condition that is not met, line 5 is a note, line 8 and 9 are hidden at the end.
function tenLines(showNotes as Boolean) as VisibleLines {
    return new VisibleLines(10, [[0, 2, 5, 8], [1, 5, 6, 10], [2, 4, 1, 4]], [true, false], showNotes);
}

(:test)
function movingSkipsTheHiddenLines(logger as Test.Logger) as Boolean {
    var lines = tenLines(false);
    Test.assertMessage(lines.isShown(0) && lines.isShown(1) && !lines.isShown(2) && !lines.isShown(5) && lines.isShown(6), "shown lines");
    Test.assertEqualMessage(lines.after(1), 6, "over both ranges");
    Test.assertEqualMessage(lines.before(6), 1, "and back");
    Test.assertEqualMessage(lines.after(7), 7, "nothing is shown after it");
    Test.assertEqualMessage(lines.before(0), 0, "nothing before the first line");
    Test.assertEqualMessage(tenLines(true).after(1), 5, "the note is shown when notes are on");
    return true;
}

(:test)
function aHiddenLineIsReplacedByTheClosestShownOne(logger as Test.Logger) as Boolean {
    var lines = tenLines(false);
    Test.assertEqualMessage(lines.closestTo(3), 6, "after it");
    Test.assertEqualMessage(lines.closestTo(9), 7, "before it at the end of the book");
    Test.assertEqualMessage(lines.closestTo(50), 7, "a line that no longer exists");
    return true;
}

(:test)
function theProgressCountsOnlyShownLines(logger as Test.Logger) as Boolean {
    var lines = tenLines(false);
    Test.assertEqualMessage(lines.percentAt(0), 0, "start");
    Test.assertEqualMessage(lines.percentAt(6), 66, "third of four lines");
    Test.assertEqualMessage(lines.percentAt(7), 100, "end");
    return true;
}

(:test)
function aPrayerStartsAgainOnANewDayAndTehillimGoesOn(logger as Test.Logger) as Boolean {
    Test.assertEqualMessage(ReadingPlace.lineFrom([40, 100, 900], false, 100, 900), 40, "the same day");
    Test.assertEqualMessage(ReadingPlace.lineFrom([40, 100, 900], false, 101, 900), 0, "the next day");
    Test.assertEqualMessage(ReadingPlace.lineFrom([40, 100, 900], false, 100, 901), 0, "another text");
    Test.assertEqualMessage(ReadingPlace.lineFrom([40, 100, 900], true, 105, 900), 40, "Tehillim");
    Test.assertEqualMessage(ReadingPlace.lineFrom(40, true, 105, 900), 40, "Tehillim saved by an older version");
    Test.assertEqualMessage(ReadingPlace.lineFrom(40, false, 105, 900), 0, "a prayer saved by an older version");
    return true;
}

(:test)
function theNextSubheadingIsTheNearestShownHeadingOfEitherKind(logger as Test.Logger) as Boolean {
    var visible = new VisibleLines(100, [[30], [40], [2]], [false], true);
    var book = new TextBook("shac", [[], 100, 10], [[0, 50], ["A", "B"]], [20, 35, 70], visible, ReaderStyle.prayer());
    Test.assertEqualMessage(book.nextSubheadingAfter(0), 20, "a subheading comes first");
    Test.assertEqualMessage(book.nextSubheadingAfter(20), 50, "then a main heading, over the hidden subheading");
    Test.assertEqualMessage(book.nextSubheadingAfter(50), 70, "then the last subheading");
    Test.assertEqualMessage(book.nextSubheadingAfter(70), 70, "nothing follows");
    Test.assertEqualMessage(book.nextHeadingAfter(0), 50, "main headings skip the subheading");
    return true;
}

(:test)
function theMarkOfALineIsNotPartOfItsText(logger as Test.Logger) as Boolean {
    Test.assertMessage(HebrewPainter.isSubheading("$ABC"), "subheading");
    Test.assertMessage(HebrewPainter.isNote("*ABC") && HebrewPainter.isNote("^ABC"), "notes");
    Test.assertEqualMessage(HebrewPainter.textOf("$ABC"), "ABC", "text without the mark");
    Test.assertEqualMessage(HebrewPainter.textOf("ABC"), "ABC", "a line of prayer");
    Test.assertEqualMessage(HebrewPainter.textOf(""), "", "an empty line");
    return true;
}

const BOUNDARY_PAGE_LINES = 8;

function linesAround(book as TextBook, first as Number, last as Number, step as Number) as Array {
    var lines = [];
    for (var top = first; top != last + step; top += step) {
        for (var offset = 0; offset < BOUNDARY_PAGE_LINES; offset++) {
            lines.add(book.line(top + offset));
        }
    }
    return lines;
}

(:test)
function pagesCrossingAChunkBoundaryShowTheSameLinesGoingDownAndUp(logger as Test.Logger) as Boolean {
    var size = Shac.chunkSize();
    var scrolled = linesAround(shacharitFor(PrayerFlags.SUNDAY), size - 12, size + 12, 1);
    var scrolledBack = linesAround(shacharitFor(PrayerFlags.SUNDAY), size + 12, size - 12, -1);
    var reference = [];
    for (var top = size - 12; top <= size + 12; top++) {
        reference.addAll(linesAround(shacharitFor(PrayerFlags.SUNDAY), top, top, 1));
    }
    Test.assertEqualMessage(scrolled.size(), reference.size(), "downwards count");
    for (var i = 0; i < reference.size(); i++) {
        Test.assertEqualMessage(scrolled[i], reference[i], "downwards line " + i);
    }
    var reversed = [];
    for (var top = size + 12; top >= size - 12; top--) {
        reversed.addAll(linesAround(shacharitFor(PrayerFlags.SUNDAY), top, top, 1));
    }
    for (var i = 0; i < reversed.size(); i++) {
        Test.assertEqualMessage(scrolledBack[i], reversed[i], "upwards line " + i);
    }
    return true;
}
