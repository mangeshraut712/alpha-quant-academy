import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CurriculumLinksTest(unittest.TestCase):
    def test_readmes_link_to_available_curriculum_notebooks(self):
        expected = set((ROOT / "curriculum").glob("[0-9]*/*/*.ipynb"))
        self.assertTrue(expected)
        sections = (
            ("README.md", "## 📚 Curriculum\n", "## 🤖 Intelligent AI Analyst"),
            ("curriculum/README.md", "## 📊 Complete Curriculum\n", "## 📈 Progress Tracking"),
        )
        for filename, start, end in sections:
            with self.subTest(readme=filename):
                readme = ROOT / filename
                section = readme.read_text(encoding="utf-8").split(start, 1)[1].split(end, 1)[0]
                targets = {
                    (readme.parent / link).resolve()
                    for link in re.findall(r"\]\(([^)]+)\)", section)
                }
                self.assertFalse(
                    {str(target.relative_to(ROOT)) for target in targets if not target.is_file()}
                )
                self.assertEqual(targets & expected, expected)


if __name__ == "__main__":
    unittest.main()
