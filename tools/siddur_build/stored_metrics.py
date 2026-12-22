import base64
import json
import re


def advances(source, table):
    first_code = int(re.search(r"const FIRST_CODE = (\d+);", source).group(1))
    rows = json.loads(re.search(rf"const {table}_ROWS = (.*);", source).group(1))
    widths = base64.b64decode(rows[0])
    return {chr(first_code + index): width for index, width in enumerate(widths)}
