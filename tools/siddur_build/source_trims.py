import siddur_build.prayer_book

TRIMS = {
    "shacharit_hallel": "קודם הוצאת ספר תורה אומרים",
    "musaf_chol_hamoed": "ביום טוב אחרי החזרה אומרים",
}


def trimmed(name, segments, trims=TRIMS):
    if name not in trims:
        return segments
    return siddur_build.prayer_book.split_before(segments, trims[name])[0]
