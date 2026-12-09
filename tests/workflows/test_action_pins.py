"""Every action a workflow uses is pinned to a full commit SHA with its exact
release as a comment (`owner/repo@<sha> # vX.Y.Z`), and Dependabot is set to
propose updates for them.

Dependabot alerts cover only actions referenced by a version, not by a SHA,
so pinned actions need Dependabot version updates (.github/dependabot.yml,
`github-actions`) to receive new releases. Its update rewrites the SHA and the
release named in the comment; a major-only comment (`# v7`) would no longer
say which release runs once the major tag moves.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.y*ml"))
USES = re.compile(r"^\s*(?:-\s+)?uses:\s*(\S+)(.*)$")
PINNED = re.compile(r"^[\w.-]+/[\w./-]+@[0-9a-f]{40}$")
RELEASE = re.compile(r"^\s*#\s*v\d+\.\d+\.\d+\s*$")


class ActionPins(unittest.TestCase):
    def test_every_action_is_pinned_to_a_sha_with_its_release(self) -> None:
        self.assertTrue(WORKFLOWS)
        seen = 0
        for path in WORKFLOWS:
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                m = USES.match(line)
                if not m or m.group(1).startswith("./"):
                    continue
                seen += 1
                where = f"{path.name}:{n}: {line.strip()}"
                self.assertRegex(m.group(1), PINNED, where)
                self.assertRegex(m.group(2), RELEASE, where)
        self.assertGreater(seen, 0)

    def test_dependabot_proposes_action_updates(self) -> None:
        config = ROOT / ".github" / "dependabot.yml"
        self.assertTrue(config.is_file(), "no .github/dependabot.yml")
        text = config.read_text(encoding="utf-8")
        entry = re.search(r"-\s*package-ecosystem:\s*[\"']?github-actions[\"']?\s*\n((?:\s{4,}.*\n?)*)", text)
        self.assertIsNotNone(entry, "no github-actions entry")
        self.assertRegex(entry.group(1), r"directory:\s*[\"']?/[\"']?\s")
        self.assertRegex(entry.group(1), r"interval:\s*[\"']?(daily|weekly|monthly)")


if __name__ == "__main__":
    unittest.main()
