import ast
import json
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

    def test_next_modules_are_published(self):
        curriculum = ROOT / "curriculum"
        roadmap = (curriculum / "README.md").read_text(encoding="utf-8")
        modules = dict(re.findall(r"^\| (\d+\.\d+) .+?\]\(([^)]+\.ipynb)\)", roadmap, re.MULTILINE))
        published = {number: curriculum / path for number, path in modules.items()}
        self.assertEqual(set(published.values()), set(curriculum.glob("[0-9]*/*/*.ipynb")))
        for path in published.values():
            notebook = json.loads(path.read_text(encoding="utf-8"))
            for cell in notebook["cells"]:
                if cell["cell_type"] != "markdown":
                    continue
                for line in "".join(cell["source"]).splitlines():
                    destination = re.search(r"\*\*Next:\*\* Module (\d+\.\d+)", line)
                    if destination:
                        number = destination[1]
                        with self.subTest(notebook=path.name, destination=number):
                            self.assertIn(number, published)
                            for link in re.findall(r"\]\(([^)]+)\)", line):
                                self.assertEqual((path.parent / link).resolve(), published[number])

    def test_legacy_data_paths_from_notebook_directory(self):
        legacy = ROOT / "curriculum/legacy"
        for filename, expected in (
            ("3_flights.ipynb", {"routes.csv", "airports.csv"}),
            ("9_3d_plotting.ipynb", {"yield_curve.csv"}),
        ):
            notebook = json.loads((legacy / filename).read_text(encoding="utf-8"))
            paths = set()
            for cell in notebook["cells"]:
                if cell["cell_type"] != "code":
                    continue
                for line in "".join(cell["source"]).splitlines():
                    if "pd.read_csv(" in line or line.startswith("listdir("):
                        arg = ast.parse(line).body[0].value.args[0]
                        # Resolve the literal paths and join(...) calls without running lesson code.
                        parts = arg.args if isinstance(arg, ast.Call) else [arg]
                        path = legacy.joinpath(*(ast.literal_eval(part) for part in parts))
                        with self.subTest(notebook=filename, path=path):
                            if line.startswith("listdir("):
                                self.assertTrue(path.is_dir())
                            else:
                                self.assertTrue(path.is_file())
                                paths.add(path.name)
            self.assertEqual(paths, expected)


if __name__ == "__main__":
    unittest.main()
