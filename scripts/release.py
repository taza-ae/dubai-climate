#!/usr/bin/env python3
"""A small release for each new month, so that the editions on Hugging Face and Kaggle and the archive on Zenodo get it.

    python3 scripts/release.py --prepare 2027-01 "ERA5 through {month}"
        raise the last number of the version in every file that names it and write the changelog entry for January 2027
    python3 scripts/release.py --publish
        release the version in CITATION.cff, if it is a new month and has no release yet (needs the gh command and GH_TOKEN)

The monthly workflow runs both. --publish runs every time, so a release that failed once is made by the next run.
A version whose changelog entry does not begin with "- New month:" is never released here: a person does that.
Standard library only.
"""
import datetime
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "taza-ae/dubai-climate"
MARK = "- New month: "
MONTHS = ("January February March April May June July August September October November December").split()


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return f.read()


def write(name, text):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def month_name(month):
    """2027-01 -> January 2027"""
    year, number = month.split("-")
    return "%s %s" % (MONTHS[int(number) - 1], year)


def version():
    return re.search(r'^version: *"?(\d+\.\d+\.\d+)', read("CITATION.cff"), re.M).group(1)


def newest_entry():
    """(number, text) of the first entry of the changelog that has a number."""
    parts = re.split(r"^## ", read("CHANGELOG.md"), flags=re.M)[1:]
    for part in parts:
        head, _, body = part.partition("\n")
        number = re.search(r"\d+\.\d+\.\d+", head)
        if number:
            return number.group(0), body.strip()
    raise ValueError("no release in CHANGELOG.md")


def prepare(month, today=None):
    today = today or datetime.datetime.now(datetime.timezone.utc).date()
    old = version()
    a, b, c = old.split(".")
    new = "%s.%s.%d" % (a, b, int(c) + 1)
    text = re.sub(r'^(version: *"?)\d+\.\d+\.\d+', r"\g<1>" + new, read("CITATION.cff"), flags=re.M)
    write("CITATION.cff", re.sub(r'^(date-released: *"?)[\d-]+', r"\g<1>" + today.isoformat(), text, flags=re.M))
    log = read("CHANGELOG.md")
    first = re.search(r"^## (.*)$", log, re.M)
    head = first.group(1).replace(old, new)
    head = re.sub(r"\d{4}-\d{2}-\d{2}", today.isoformat(), head)
    entry = "## %s\n\n%s%s.\n\n" % (head, MARK, month)
    write("CHANGELOG.md", log[:first.start()] + entry + log[first.start():])
    for path in glob.glob(os.path.join(ROOT, ".github", "editions", "*", "notebook.py")):
        name = os.path.relpath(path, ROOT)
        write(name, re.sub(r'^(RELEASE *= *".*?v)\d+\.\d+\.\d+', r"\g<1>" + new, read(name), flags=re.M))
    readme = read("README.md")
    write("README.md", re.sub(r"(?i)(\bversion(?: *= *\{| ))%s" % re.escape(old), r"\g<1>" + new, readme))
    print("%s -> %s" % (old, new))
    return new


def publish(run=subprocess.run):
    number, notes = newest_entry()
    if number != version() or not notes.startswith(MARK):
        print("v%s is not a monthly release: nothing to publish" % number)
        return 0
    tag = "v" + number
    if run(["gh", "release", "view", tag, "--repo", REPO], capture_output=True).returncode == 0:
        print("%s is already released" % tag)
        return 0
    month = notes.splitlines()[0][len(MARK):].rstrip(".")
    text = notes + ("\n\nThe tables on [Hugging Face](https://huggingface.co/datasets/%s) and "
                    "[Kaggle](https://www.kaggle.com/datasets/%s) follow within a day." % (REPO, REPO.replace("taza-ae/", "tazaae/")))
    return run(["gh", "release", "create", tag, "--repo", REPO, "--target", "main", "--title", "%s: %s" % (tag, month),
                "--notes", text]).returncode


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prepare"] and len(sys.argv) == 4:
        prepare(sys.argv[3].format(month=month_name(sys.argv[2])))
    elif sys.argv[1:] == ["--publish"]:
        sys.exit(publish())
    else:
        sys.exit(__doc__)
