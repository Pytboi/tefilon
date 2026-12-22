import re

import siddur_build.hebrew_codec

MIRRORED = {"(": ")", ")": "("}
DIGIT_RUN = re.compile(r"[0-9]+")


def clusters(encoded):
    result = []
    for code in encoded:
        if result and siddur_build.hebrew_codec.is_mark(code):
            result[-1] += code
        else:
            result.append(code)
    return result


def to_visual(encoded):
    reversed_clusters = "".join(MIRRORED.get(cluster, cluster) for cluster in reversed(clusters(encoded)))
    return DIGIT_RUN.sub(lambda match: match.group(0)[::-1], reversed_clusters)
