"""A new month becomes one release with one number everywhere: python3 -m unittest discover -s tests"""
import datetime
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import release  # noqa: E402


class MonthlyRelease(unittest.TestCase):
    def setUp(self):
        self.copy = tempfile.mkdtemp()
        for name in ("CITATION.cff", "CHANGELOG.md", "README.md", ".zenodo.json"):
            shutil.copy(os.path.join(ROOT, name), self.copy)
        shutil.copytree(os.path.join(ROOT, ".github"), os.path.join(self.copy, ".github"))
        self.addCleanup(shutil.rmtree, self.copy)
        self.addCleanup(setattr, release, "ROOT", release.ROOT)
        release.ROOT = self.copy
        self.calls = []

    def gh(self, known):
        def run(command, **_):
            self.calls.append(command)
            return types.SimpleNamespace(returncode=0 if command[2] == "create" or command[3] in known else 1)
        return run

    def test_every_file_names_the_new_release(self):
        old = release.version()
        new = release.prepare("January 2027", datetime.date(2026, 12, 31))
        self.assertEqual(new.split(".")[:2], old.split(".")[:2])
        self.assertEqual(int(new.split(".")[2]), int(old.split(".")[2]) + 1)
        self.assertEqual(release.newest_entry(), (new, "- New month: January 2027."))
        self.assertIn("2026-12-31", release.read("CITATION.cff"))
        check = subprocess.run([sys.executable, os.path.join(self.copy, ".github", "check_version.py")],
                               capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout)

    def test_month_name(self):
        self.assertEqual(release.month_name("2027-01"), "January 2027")
        self.assertEqual(release.month_name("2026-12"), "December 2026")

    def test_a_new_month_is_released_once(self):
        new = release.prepare("January 2027")
        self.assertEqual(release.publish(self.gh(known=())), 0)
        self.assertEqual(self.calls[-1][:4], ["gh", "release", "create", "v" + new])
        self.calls.clear()
        release.publish(self.gh(known=("v" + new,)))
        self.assertEqual([c[2] for c in self.calls], ["view"])

    def test_a_version_prepared_by_a_person_is_left_to_the_person(self):
        text = release.read("CHANGELOG.md")
        number = release.version()
        release.write("CHANGELOG.md", "# Changelog\n\n## v%s\n\n- A correction.\n\n%s" % (number, text.split("\n", 1)[1]))
        release.publish(self.gh(known=()))
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
