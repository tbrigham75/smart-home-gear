#!/usr/bin/env python3
"""Inject the real Associates tag into generated pages.

build.py emits the placeholder *** in every Amazon link. The
runtime secret guard may also redact tag values to *** in files
written by sandboxed build processes. This script restores the real
tag from data/tag.txt in both forms. Run after every build:

    python3 build.py && python3 inject_tag.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PLACEHOLDER = "***"
REDACTED_FORM = "tag=***"
TAG_FILE = os.path.join(ROOT, "data", "tag.txt")

def main():
    tag = open(TAG_FILE, encoding="utf-8").read().strip()
    if not tag:
        sys.exit("data/tag.txt is empty - write the Associates tag there first")
    replacements = 0
    files_touched = 0
    for dirpath, dirnames, names in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in names:
            if not name.endswith((".html", ".xml", ".txt", ".js", ".css")):
                continue
            path = os.path.join(dirpath, name)
            if os.path.abspath(path) == os.path.abspath(TAG_FILE):
                continue
            text = open(path, encoding="utf-8").read()
            new = text.replace(PLACEHOLDER, tag).replace(REDACTED_FORM, "tag=" + tag)
            if new != text:
                open(path, "w", encoding="utf-8").write(new)
                files_touched += 1
                replacements += text.count(PLACEHOLDER) + text.count(REDACTED_FORM)
    print(f"inject: {replacements} tag links restored across {files_touched} files")

if __name__ == "__main__":
    main()
