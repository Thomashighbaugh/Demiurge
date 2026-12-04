"""Workspace setup must point at the checkout without putting data inside it."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/demiurge-init/scripts"))

from init_workspace import init_workspace  # noqa: E402


class WorkspaceTests(unittest.TestCase):
    def test_writes_config_pointing_at_the_checkout(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "Demiurge"
            init_workspace(ROOT, target)
            config = json.loads((target / "opencode.jsonc").read_text())
            self.assertEqual(config["skills"], [str(ROOT / "skills")])
            self.assertEqual(config["references"]["demiurge"]["path"], str(ROOT))
            self.assertEqual(config["instructions"], [str(ROOT / "AGENTS.md")])
            self.assertTrue((target / "learners").is_dir())
            self.assertTrue((target / "courses").is_dir())
            commands = target / ".opencode/commands"
            self.assertTrue((commands / "demiurge-teach.md").is_file())
            self.assertTrue((target / ".opencode/agents/lesson-worker.md").is_file())
            servers = set(config["mcp"]["servers"])
            self.assertEqual(servers, {"khan-academy", "excalidraw", "pinepaper"})

    def test_refuses_a_target_inside_the_checkout(self):
        with self.assertRaisesRegex(ValueError, "outside the checkout"):
            init_workspace(ROOT, ROOT / "tmp-workspace", write=False)

    def test_refuses_to_overwrite_without_force(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary)
            (target / "opencode.jsonc").write_text("{}")
            with self.assertRaisesRegex(ValueError, "already exists"):
                init_workspace(ROOT, target)
            init_workspace(ROOT, target, force=True)
            self.assertIn("$schema", (target / "opencode.jsonc").read_text())

    def test_workspace_links_the_harness_and_ignores_learner_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "ws"
            init_workspace(ROOT, target)
            self.assertTrue((target / "skills").is_symlink())
            self.assertTrue((target / "skills/learning-orchestrator/SKILL.md").is_file())
            self.assertTrue((target / "teachers").is_symlink())
            self.assertTrue((target / "AGENTS.md").is_file())
            self.assertIn("learners/", (target / ".gitignore").read_text())
            self.assertIn("/demiurge-teach", (target / "README.md").read_text())
            flake = (target / "flake.nix").read_text()
            self.assertIn(f'path:{ROOT}', flake)
            self.assertIn("devShells = demiurge.devShells;", flake)

    @unittest.skipUnless(shutil.which("git"), "git is unavailable")
    def test_git_flag_initialises_an_empty_repository(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "ws"
            result = init_workspace(ROOT, target, git_init=True)
            self.assertTrue((target / ".git").is_dir())
            self.assertTrue(any("git repository" in note for note in result["notes"]))

    def test_inherited_harness_git_directory_is_removed(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "copy"
            (target / "skills/learning-orchestrator").mkdir(parents=True)
            (target / "skills/learning-orchestrator/SKILL.md").write_text("x")
            (target / "AGENTS.md").write_text("x")
            (target / ".git").mkdir()
            result = init_workspace(ROOT, target)
            self.assertFalse((target / ".git").exists())
            self.assertTrue(any("Removed" in note for note in result["notes"]))

    def test_print_mode_writes_nothing(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "Demiurge"
            result = init_workspace(ROOT, target, write=False)
            self.assertFalse(target.exists())
            self.assertEqual(result["config"]["skills"], [str(ROOT / "skills")])


if __name__ == "__main__":
    unittest.main()
