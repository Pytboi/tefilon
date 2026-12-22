import json
import pathlib
import urllib.parse
import urllib.request

import siddur_build.blessings
import siddur_build.festival_offerings
import siddur_build.musaf_sections
import siddur_build.shacharit_sections
import siddur_build.weekday_services

SOURCES_DIR = pathlib.Path(__file__).resolve().parent.parent / "sources"
API = "https://www.sefaria.org/api/v3/texts/"


def _fetched(parts):
    return {part.file_name: part.ref for part in parts if part.ref}


SOURCES = {
    "tehillim": "Psalms",
    "zohar_pinchas": "Zohar, Pinchas",
    **_fetched(siddur_build.shacharit_sections.PARTS),
    **_fetched(siddur_build.weekday_services.MINCHA_PARTS + siddur_build.weekday_services.ARVIT_PARTS),
    **_fetched(siddur_build.musaf_sections.PARTS),
    **siddur_build.festival_offerings.REFS,
    **{blessing.file_name: blessing.ref for blessing in siddur_build.blessings.BOOK},
}


def fetch_hebrew(ref):
    url = API + urllib.parse.quote(ref) + "?version=hebrew"
    request = urllib.request.Request(url, headers={"User-Agent": "siddur-build"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.load(response)["versions"][0]


def save_source(name, ref):
    version = fetch_hebrew(ref)
    record = {"ref": ref, "versionTitle": version["versionTitle"], "license": version.get("license"), "text": version["text"]}
    path = SOURCES_DIR / f"{name}.json"
    path.write_text(json.dumps(record, ensure_ascii=False), encoding="utf-8")
    print(name, version["versionTitle"], version.get("license"), path.stat().st_size)


def main():
    SOURCES_DIR.mkdir(exist_ok=True)
    for name, ref in SOURCES.items():
        if not (SOURCES_DIR / f"{name}.json").exists():
            save_source(name, ref)


if __name__ == "__main__":
    main()
