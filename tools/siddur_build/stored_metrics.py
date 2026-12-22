import json
import re


def advances(source, table):
    first_code = int(re.search(r"const FIRST_CODE = (\d+);", source).group(1))
    widths = json.loads(re.search(rf"const {table} = (.*);", source).group(1))[0]
    return {chr(first_code + index): width for index, width in enumerate(widths)}
