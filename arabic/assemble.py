#!/usr/bin/env python3
"""Assemble the Arabic gettext catalog (ar/messages.po) from messages.pot plus
the translation chunks in arabic/tr-00N.json.

Run from the repository root: python3 arabic/assemble.py
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
POT = os.path.join(REPO, "top_speed_net", "languages", "client", "messages.pot")
OUT = os.path.join(REPO, "top_speed_net", "languages", "client", "ar", "messages.po")

HEADER = '''# Arabic translation for Top Speed Remake.
# This file is distributed under the same license as the package (GPL-3.0).
#
msgid ""
msgstr ""
"Project-Id-Version: TopSpeed Remake\\n"
"PO-Revision-Date: 2026-12-12 00:00+0200\\n"
"Language-Team: Arabic\\n"
"Language: ar\\n"
"MIME-Version: 1.0\\n"
"Content-Type: text/plain; charset=UTF-8\\n"
"Content-Transfer-Encoding: 8bit\\n"
"Plural-Forms: nplurals=6; plural=(n==0 ? 0 : n==1 ? 1 : n==2 ? 2 : n%100>=3 && n%100<=10 ? 3 : n%100>=11 ? 4 : 5);\\n"'''


def escape(text):
    return (text.replace("\\", "\\\\").replace('"', '\\"')
                .replace("\n", "\\n").replace("\t", "\\t"))


def main():
    with open(POT, encoding="utf-8") as handle:
        pot = handle.read()
    blocks = [block for block in pot.split("\n\n") if "msgid" in block]

    translations = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "tr-*.json"))):
        with open(path, encoding="utf-8") as handle:
            for key, value in json.load(handle).items():
                translations[int(key)] = value

    out = [HEADER]
    for index, block in enumerate(blocks, 1):
        if "Project-Id-Version: PACKAGE VERSION" in block:
            continue
        lines = []
        skipping = False
        for line in block.split("\n"):
            if line.startswith("msgstr"):
                skipping = True
                continue
            if skipping:
                if line.startswith('"'):
                    continue
                skipping = False
            lines.append(line)
        lines.append('msgstr "%s"' % escape(translations.get(index, "")))
        out.append("\n".join(lines))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as handle:
        handle.write("\n\n".join(out) + "\n")
    print("wrote %s with %d entries (%d translated)" % (OUT, len(blocks), len(translations)))


if __name__ == "__main__":
    main()
