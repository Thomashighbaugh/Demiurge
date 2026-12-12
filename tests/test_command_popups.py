"""Every demiurge command must route learner choices through the question popup."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
COMMANDS = ROOT / '.opencode/commands'
RULE = ROOT / 'skills/learning-orchestrator/references/asking-the-learner.md'


class CommandPopupTests(unittest.TestCase):
    def test_every_command_names_the_question_tool(self):
        command_files = sorted(COMMANDS.glob('demiurge-*.md'))
        self.assertEqual(len(command_files), 11, [path.name for path in command_files])
        for path in command_files:
            with self.subTest(command=path.name):
                self.assertIn('`question` tool', path.read_text())

    def test_command_files_point_at_the_shared_rule(self):
        for path in sorted(COMMANDS.glob('demiurge-*.md')):
            with self.subTest(command=path.name):
                self.assertIn('asking-the-learner.md', path.read_text())

    def test_rule_file_keeps_the_prose_questions_in_chat(self):
        text = RULE.read_text()
        self.assertIn('decision goes in a popup', text)
        self.assertIn('Teaching checks', text)
        self.assertIn('(Recommended)', text)

    def test_rule_file_is_linked_from_its_skill(self):
        skill = (ROOT / 'skills/learning-orchestrator/SKILL.md').read_text()
        self.assertIn('references/asking-the-learner.md', skill)
        course = (ROOT / 'skills/course-design/SKILL.md').read_text()
        self.assertIn('asking-the-learner.md', course)


if __name__ == '__main__':
    unittest.main()
