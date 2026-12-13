"""Checks that each skill has valid front matter and that install.py works. Run: python3 -m unittest discover tests"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"


def front_matter(text: str) -> dict:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    fields = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip().strip('"')
    return fields


class SkillTests(unittest.TestCase):
    def test_each_skill_has_name_and_description(self):
        folders = [p for p in SKILLS.iterdir() if p.is_dir()]
        self.assertTrue(folders)
        for folder in folders:
            with self.subTest(skill=folder.name):
                fields = front_matter((folder / "SKILL.md").read_text(encoding="utf-8"))
                self.assertEqual(fields.get("name"), folder.name)
                self.assertGreater(len(fields.get("description", "")), 40)
                self.assertLessEqual(len(fields["description"]), 1024)

    def test_install_and_uninstall_into_a_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = lambda *a: subprocess.run([sys.executable, str(REPO / "install.py"), "--project", tmp, *a],
                                            capture_output=True, text=True)
            self.assertEqual(run().returncode, 0)
            for folder in SKILLS.iterdir():
                self.assertTrue((Path(tmp) / ".agents/skills" / folder.name / "SKILL.md").is_file())
                self.assertTrue((Path(tmp) / ".claude/skills" / folder.name / "SKILL.md").is_file())
            self.assertIn("ok", run().stdout)
            self.assertEqual(run("--uninstall").returncode, 0)
            self.assertEqual(list((Path(tmp) / ".claude/skills").iterdir()), [])


if __name__ == "__main__":
    unittest.main()
