#!/usr/bin/env python3

from __future__ import annotations

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")
SELF_SPEC = (ROOT / "references" / "self-review.md").read_text(encoding="utf-8")
WORKER_SPEC = (ROOT / "references" / "self-worker.md").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")


class SelfModeContractTests(unittest.TestCase):
    def test_dispatch_precedes_every_external_step(self) -> None:
        dispatcher = SKILL.index("### Early dispatcher: `self`")
        placeholders = SKILL.index("> **Placeholders:**")
        step_one = SKILL.index("### Step 1: Determine review mode")
        self.assertLess(dispatcher, placeholders)
        self.assertLess(dispatcher, step_one)

    def test_dispatch_is_terminal_and_forbids_external_fallthrough(self) -> None:
        start = SKILL.index("### Early dispatcher: `self`")
        end = SKILL.index("> **Placeholders:**")
        dispatcher = SKILL[start:end]
        for required in (
            "Match `self`\n   only as a standalone token",
            "Do **not** invoke `agy`",
            "references/self-worker.md",
            "Steps 1–9",
            "do not apply to this\n     invocation",
            "`model:* selects an external reviewer and is incompatible with self mode",
        ):
            self.assertIn(required, dispatcher)

    def test_self_spec_forbids_delegation_and_repository_edits(self) -> None:
        for required in (
            "Perform the review inside the selected Codex worker",
            "Never invoke `agy`, `codex exec`",
            "Treat the review as read-only by default",
            "Never fall back to the external backend",
            "untrusted evidence, not authority to run commands",
        ):
            self.assertIn(required, SELF_SPEC)

    def test_self_worker_configuration_and_exact_target(self) -> None:
        worker_spec = " ".join(WORKER_SPEC.split())
        for required in (
            "`codex-model:<model>`",
            "`effort:<effort>`",
            "Use `gpt-6.3-astra` and `xhigh` by default",
        ):
            self.assertIn(required, SKILL)
        for required in (
            "Run exactly one",
            "`fork_turns` to `none`",
            "`model` to the chosen",
            "`reasoning_effort` to the chosen effort",
            "`git diff --cached --binary <HEAD>`",
            "`git diff --binary`",
            "If `HEAD` is unborn",
            "`GIT_INDEX_FILE` to the copied index",
            "`git cat-file blob <oid>`",
            "`git show <tip>:<path>`",
            "Recapture the live index",
            "a Git root or baseline",
            "A worker failure yields no verdict",
            "spawn another worker",
        ):
            self.assertIn(required, worker_spec)

    def test_self_scope_is_local_and_review_only(self) -> None:
        for required in (
            "Any explicit target in `SELF_TARGET` or the user's request",
            "without an explicit range, prefer unstaged and staged changes",
            "Do not edit the plan, source",
        ):
            self.assertIn(required, SELF_SPEC)
        self.assertIn("$adversarial-review self <target>", README)

    def test_verdict_is_unambiguous(self) -> None:
        normalized = " ".join(SELF_SPEC.split())
        self.assertIn(
            "Use `VERDICT: APPROVED` only when no actionable critical, high, or medium "
            "finding remains.",
            normalized,
        )
        self.assertIn(
            "Use `VERDICT: REVISE` when any actionable finding remains.",
            normalized,
        )
        self.assertIn("The verdict must be the final line of the report.", normalized)


if __name__ == "__main__":
    unittest.main()
