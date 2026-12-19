#!/usr/bin/env python3
"""Android size on the showcase pages: what Google Play downloads to a phone, from the production AAB.

    python3 tools/app_size.py --aab VecturaBook-2.8.5-14249-…-release.aab   # measure with bundletool and write the pages
    python3 tools/app_size.py --mb 22                                       # write a number already measured
    python3 tools/app_size.py --check                                       # print what the pages say now

German 19.12.2026: the number is the real one and is renewed with every release to production (step of the release
skill mak-vypusk). Measure = bundletool build-apks + get-size total over all device configurations; the page shows the
largest download, rounded to whole MB (10^6 bytes, as Play shows it).
"""
from __future__ import annotations

import argparse
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUNDLETOOL = os.environ.get("BUNDLETOOL", str(pathlib.Path.home() / "dev/bin/bundletool-all-1.18.3.jar"))

# page → (what is there now, in any older wording; how it is written with N)
PAGES = {
    "index.html": (r"~\d+ MB (?:install size on Android|download from Google Play)", "~{n} MB download from Google Play"),
    "ru.html": (r"~\d+ МБ (?:размер установки на Android|скачивание из Google Play)", "~{n} МБ скачивание из Google Play"),
    "he.html": (r"כ-\d+ MB (?:גודל התקנה באנדרואיד|הורדה מ-Google Play)", "כ-{n} MB הורדה מ-Google Play"),
    "versions.html": (r"~\d+ MB (?:install size|download from Google Play)", "~{n} MB download from Google Play"),
}


def measure(aab: str) -> int:
    with tempfile.TemporaryDirectory() as d:
        apks = os.path.join(d, "a.apks")
        subprocess.run(["java", "-jar", BUNDLETOOL, "build-apks", f"--bundle={aab}", f"--output={apks}"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        out = subprocess.run(["java", "-jar", BUNDLETOOL, "get-size", "total", f"--apks={apks}"],
                             check=True, capture_output=True, text=True).stdout.split()
    lo, hi = (int(x) for x in out[-1].split(","))
    print(f"скачивание из Play: {lo / 1e6:.1f}–{hi / 1e6:.1f} МБ")
    return round(hi / 1e6)


def write(n: int) -> int:
    bad = 0
    for name, (pat, text) in PAGES.items():
        p = ROOT / name
        s = p.read_text(encoding="utf-8")
        new, k = re.subn(pat, text.format(n=n), s)
        if k != 1:
            print(f"{name}: строка размера найдена {k} раз — нужен ровно 1", file=sys.stderr)
            bad += 1
            continue
        if new != s:
            p.write_text(new, encoding="utf-8")
        print(f"{name}: {text.format(n=n)}")
    return 1 if bad else 0


def check() -> int:
    for name, (pat, _) in PAGES.items():
        found = re.findall(pat, (ROOT / name).read_text(encoding="utf-8"))
        print(f"{name}: {found}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--aab")
    g.add_argument("--mb", type=int)
    g.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        sys.exit(check())
    sys.exit(write(a.mb if a.mb else measure(a.aab)))
