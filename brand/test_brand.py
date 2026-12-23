"""Break each brand rule in a copy of the library and confirm that the check reports it."""

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import brand

FOLDERS = ["brand", "originals", "merch", "cut", "proof", "motion", "models", "prints", "V2"]


class Library(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for folder in FOLDERS:
            shutil.copytree(
                brand.ROOT / folder,
                self.root / folder,
                copy_function=lambda source, target: Path(target).symlink_to(source),
            )

    def edit(self, name, old, new):
        path = self.root / name
        text = path.read_text()
        self.assertIn(old, text)
        path.unlink()
        path.write_text(text.replace(old, new))

    def assert_fails(self, name):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            brand.check(self.root)
        failed = [line.split()[1] for line in out.getvalue().splitlines() if line.startswith("FAIL")]
        self.assertIn(name, failed)

    def test_library_passes_and_reports_the_held_hoodie(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(brand.check(self.root), 0)
        self.assertIn("HELD V2/design/H05.svg", out.getvalue())

    def test_default_is_the_full_color_logo_1(self):
        self.assertEqual(brand.logo(self.root), self.root / "merch/Logo-night.svg")
        self.assertEqual(brand.logo(self.root, "Icon", "light"), self.root / "merch/Icon-day.svg")

    def test_changed_logo_color(self):
        self.edit("merch/Logo-night.svg", "#FF9C36", "#00FF00")
        self.assert_fails("default_logo")
        self.assert_fails("approval_lock")

    def relock_changed_logo(self):
        self.edit("merch/Logo-ink.svg", "#0C0C0C", "#0D0D0D")
        lock = self.root / "brand/locked.sha256"
        old = next(line for line in lock.read_text().splitlines() if line.endswith("merch/Logo-ink.svg"))
        new = brand.sha256((self.root / "merch/Logo-ink.svg").read_bytes()).hexdigest()
        self.edit("brand/locked.sha256", old, f"{new}  merch/Logo-ink.svg")
        locks = [self.root / "proof/originals.sha256", lock]
        return brand.sha256(b"".join(f.read_bytes() for f in locks)).hexdigest()

    def approve(self, by, digest):
        entry = {"by": by, "date": "2030-01-02", "covers": "test", "locks_sha256": digest}
        self.edit("brand/defaults.json", '"approvals": []', f'"approvals": [{json.dumps(entry)}]')

    def test_baseline_claims_no_approval(self):
        self.assertEqual(json.loads((brand.ROOT / "brand/defaults.json").read_text())["approval"]["approvals"], [])
        self.assertIn("No approval recorded", brand.approval_lock(self.root))

    def test_changed_logo_without_approval(self):
        self.relock_changed_logo()
        self.assert_fails("approval_lock")

    def test_changed_logo_approved_by_someone_else(self):
        self.approve("Someone else", self.relock_changed_logo())
        self.assert_fails("approval_lock")

    def test_approval_of_a_different_change(self):
        self.relock_changed_logo()
        self.approve("Rick", "0" * 64)
        self.assert_fails("approval_lock")

    def test_changed_logo_approved_by_rick(self):
        self.approve("Rick", self.relock_changed_logo())
        self.assertIn("Rick approved on 2030-01-02", brand.approval_lock(self.root))

    def test_unapproved_logo_file(self):
        (self.root / "merch/Logo-neon.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg'/>")
        self.assert_fails("approval_lock")

    def test_animation_that_does_not_transform(self):
        clip = self.root / "motion/Relay.glb"
        clip.unlink()
        clip.symlink_to(brand.ROOT / "models/Logo.glb")
        self.assert_fails("power_animation")

    def test_video_without_editable_source(self):
        (self.root / "V2/film/F14.blend").unlink()
        self.assert_fails("source_files")

    def test_part_without_printer_file(self):
        (self.root / "prints/KeyTag.3mf").unlink()
        self.assert_fails("source_files")

    def test_unsigned_design(self):
        self.edit("V2/design/T01.svg", ' d="M46.37,', ' d="M47.37,')
        self.assert_fails("signature")

    def test_hoodie_back_with_logo_and_no_hold(self):
        self.edit("brand/defaults.json", '"held": ["V2/design/H05.svg"]', '"held": []')
        self.assert_fails("signature")

    def test_corrected_hoodie_back_must_drop_its_hold(self):
        svg = self.root / "V2/design/H05.svg"
        svg.unlink()
        svg.write_text("<svg xmlns='http://www.w3.org/2000/svg'><path d='M0 0h1'/></svg>")
        self.assert_fails("signature")
        self.edit("brand/defaults.json", '"held": ["V2/design/H05.svg"]', '"held": []')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(brand.check(self.root), 0)

    def test_rule_without_a_working_check(self):
        self.edit("brand/rules.json", "check:default_logo", "check:gone")
        self.assert_fails("rule_coverage")

    def test_reworded_rule(self):
        skill = self.root / "SKILL.md"
        rules = json.loads((self.root / "brand/rules.json").read_text())
        skill.write_text("\n".join(f"{r['id']}. {r['rule']}" for r in rules))
        self.assertEqual(brand.parity(self.root, skill), [])
        self.edit("brand/rules.json", "Suggest changes to Rick", "Suggest edits to Rick")
        self.assertEqual(brand.parity(self.root, skill), ["3"])


class Review(unittest.TestCase):
    def fill(self, concept, **answers):
        answers = {"Signature": "subtle", "Response": "I'd use it.", "Decision": "keep"} | {
            k.replace("_", " "): v for k, v in answers.items()
        }
        lines = []
        for line in brand.sheet(brand.ROOT, concept).splitlines():
            label, colon, value = line.partition(":")
            if line.startswith("- ") and colon and (not value.strip() or label[2:] in answers):
                line = f"{label}: {answers.get(label[2:], 'filled')}"
            lines.append(line)
        return "\n".join(lines)

    def problems(self, stage, concept, **answers):
        return brand.review(brand.ROOT, self.fill(concept, **answers), stage)

    def test_complete_sheet_passes_every_stage(self):
        for stage in brand.STAGES:
            self.assertEqual(self.problems(stage, "T06"), [])

    def test_blank_sheet_reports_each_missing_answer(self):
        problems = brand.review(brand.ROOT, brand.sheet(brand.ROOT, "T01"), "show")
        for label in ("Purpose", "Audience", "Where they use it", "Preview"):
            self.assertIn(f"{label} is empty", problems)

    def test_fixed_scene_cannot_change(self):
        self.assertEqual(brand.review(brand.ROOT, self.fill("T07"), "show"), [])
        self.assertTrue(self.problems("show", "T07", Example_scene="A gamer asleep"))

    def test_real_mug_is_required(self):
        self.assertTrue(self.problems("show", "P02", Mockup="Illustration"))

    def test_production_needs_the_name_on_it(self):
        self.assertEqual(self.problems("production", "T01", Response="I love it."), [])
        self.assertTrue(self.problems("production", "T01", Response="I wouldn’t put our name on it."))
        self.assertTrue(self.problems("production", "T01", Response="Fine"))

    def test_hoodie_colors_are_tested_or_black_or_white(self):
        self.assertEqual(self.problems("show", "H01", Garment_colors="black, white", Color_test="n/a"), [])
        self.assertTrue(self.problems("show", "H01", Garment_colors="navy", Color_test="n/a"))
        self.assertEqual(self.problems("show", "H01", Garment_colors="navy", Color_test="sample photo"), [])

    def test_held_hoodie_stops_at_production(self):
        self.assertEqual(self.problems("show", "H05", Garment_colors="black"), [])
        self.assertIn("H05 is held in brand/defaults.json", self.problems("production", "H05", Garment_colors="black"))

    def test_retiring_a_product_needs_its_audience_count(self):
        rejected = ["n/a", "0", "0,100", "-5", "1.5", "1,2", "12,00", "1 200", "100+", "10-20", "about 40", "40 people", "1 person or maybe none"]
        for count in rejected:
            with self.subTest(count):
                self.assertEqual(
                    self.problems("launch", "T01", Decision="retire", People_who_saw_it=count),
                    ["People who saw it must be one positive whole number before you retire it"],
                )
        for count in ("1", "40", "1200", "1,200", "1,200,000"):
            with self.subTest(count):
                self.assertEqual(self.problems("launch", "T01", Decision="retire", People_who_saw_it=count), [])


if __name__ == "__main__":
    unittest.main()
