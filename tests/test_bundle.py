"""A learner bundle must round-trip, reject tampering, and refuse silent overwrite."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LEARNER = ROOT / "skills/learner-tracking/scripts/learner_state.py"
sys.path.insert(0, str(ROOT / "skills/learner-tracking/scripts"))

from bundle import export_bundle, import_bundle  # noqa: E402


def init_learner(root, learner="alex"):
    subprocess.run([sys.executable, str(LEARNER), "--root", str(root), "init", learner],
                   check=True, capture_output=True)


class BundleTests(unittest.TestCase):
    def test_round_trip_restores_state_and_course_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "source"
            init_learner(source)
            course = source / "alex/courses/demo"
            course.mkdir(parents=True)
            (course / "course.json").write_text('{"id": "demo"}\n')
            bundle = base / "alex.json"
            payload = export_bundle(source, "alex", bundle)
            self.assertIn("state.json", payload["files"])
            self.assertIn("courses/demo/course.json", payload["files"])

            target = base / "target"
            import_bundle(bundle, target)
            self.assertEqual((target / "alex/state.json").read_text(),
                             (source / "alex/state.json").read_text())
            self.assertEqual((target / "alex/courses/demo/course.json").read_text(),
                             '{"id": "demo"}\n')

    def test_tampered_bundle_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "source"
            init_learner(source)
            bundle = base / "alex.json"
            export_bundle(source, "alex", bundle)
            data = json.loads(bundle.read_text())
            data["files"]["state.json"] = data["files"]["state.json"].replace("alex", "mallory")
            bundle.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                import_bundle(bundle, base / "target")

    def test_existing_records_need_force(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "source"
            init_learner(source)
            bundle = base / "alex.json"
            export_bundle(source, "alex", bundle)
            with self.assertRaisesRegex(ValueError, "already has records"):
                import_bundle(bundle, source)
            import_bundle(bundle, source, force=True)

    def test_media_is_reported_not_embedded(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            source = base / "source"
            init_learner(source)
            (source / "alex/courses/demo").mkdir(parents=True)
            (source / "alex/courses/demo/lesson.mp4").write_bytes(b"video")
            payload = export_bundle(source, "alex", base / "alex.json")
            self.assertIn("courses/demo/lesson.mp4", payload["not_embedded"])


if __name__ == "__main__":
    unittest.main()
