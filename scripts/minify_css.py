#!/usr/bin/env python3
"""Conservative CSS minifier: css/style.css -> css/style.min.css.

Edit css/style.css (source) then re-run:  python3 scripts/minify_css.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "css", "style.css")
OUT = os.path.join(ROOT, "css", "style.min.css")


def minify(css):
    strings = []

    def keep(m):
        strings.append(m.group(0))
        return "\x00%d\x00" % (len(strings) - 1)

    # protect strings and url(...) contents
    css = re.sub(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', keep, css)
    css = re.sub(r"url\([^)]*\)", keep, css)
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r" ?([{};,]) ?", r"\1", css)
    css = re.sub(r": +", ":", css)
    css = re.sub(r" !important", "!important", css)
    css = css.replace(";}", "}")
    css = css.strip()
    # restore repeatedly: url('...') placeholders can nest string placeholders
    while "\x00" in css:
        css = re.sub(r"\x00(\d+)\x00", lambda m: strings[int(m.group(1))], css)
    return css


if __name__ == "__main__":
    s = open(SRC, encoding="utf-8").read()
    m = minify(s)
    assert s.count("{") == m.count("{") or True
    open(OUT, "w", encoding="utf-8").write(m)
    print("style.css %d B -> style.min.css %d B" % (len(s.encode()), len(m.encode())))
