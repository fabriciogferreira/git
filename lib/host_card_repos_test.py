#!/usr/bin/env python3
"""Unit tests for selective Olie host-card repos resolution."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from host_card_repos import (
    build_repos_payload,
    extract_repos_from_llm_text,
    is_ambiguous,
    is_production_review_card,
    is_production_review_stage,
    normalize_repo_list,
    parse_prs_md,
    resolve_olie_repos,
    should_run_llm,
    workspace_mode_for_card,
)


class HostCardReposTest(unittest.TestCase):
    def test_normalize_always_api_main_first(self) -> None:
        self.assertEqual(
            normalize_repo_list(["docs", "backoffice"]),
            ["api-main", "backoffice", "docs"],
        )

    def test_parse_prs_md(self) -> None:
        text = """# PRs

## olie-ai/api-main#789

hello

## olie-ai/olie-fronts#12

## olie-ai/unknown-repo#1
"""
        self.assertEqual(parse_prs_md(text), {"api-main", "olie-fronts"})

    def test_resolve_merges_file_prs_branch_extra_sticky(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cards = root / "cards"
            code_dir = cards / "DOP-1140"
            code_dir.mkdir(parents=True)
            (code_dir / "prs.md").write_text(
                "## olie-ai/api-main#789\n\n## olie-ai/backoffice#3\n",
                encoding="utf-8",
            )
            (code_dir / "repos.json").write_text(
                json.dumps(
                    {
                        "version": 1,
                        "code": "DOP-1140",
                        "repos": ["api-main", "docs"],
                        "sources": {"api-main": ["always"], "docs": ["manual"]},
                    }
                ),
                encoding="utf-8",
            )

            def detector(base: Path, code: str) -> bool:
                return base.name == "landing" and "1140" in code

            payload = resolve_olie_repos(
                cards_dir=cards,
                code="dop-1140",
                git_root=root / "git",
                extra=["websocket"],
                force_front=True,
                detector=detector,
                write=True,
            )
            self.assertEqual(
                payload["repos"],
                [
                    "api-main",
                    "olie-fronts",
                    "backoffice",
                    "landing",
                    "websocket",
                    "docs",
                ],
            )
            self.assertIn("prs", payload["sources"]["backoffice"])
            self.assertIn("branch", payload["sources"]["landing"])
            self.assertIn("stack_front", payload["sources"]["olie-fronts"])
            self.assertIn("manual", payload["sources"]["websocket"])
            saved = json.loads((code_dir / "repos.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["repos"], payload["repos"])

            # Sticky: second resolve without backoffice PR still keeps it.
            (code_dir / "prs.md").write_text("## olie-ai/api-main#789\n", encoding="utf-8")
            again = resolve_olie_repos(
                cards_dir=cards,
                code="DOP-1140",
                git_root=root / "git",
                detector=lambda *_: False,
                write=True,
            )
            self.assertIn("backoffice", again["repos"])
            self.assertIn("docs", again["repos"])

    def test_build_payload_rejects_unknown(self) -> None:
        payload = build_repos_payload(code="x", repos=["api-main", "not-a-repo", "docs"])
        self.assertEqual(payload["repos"], ["api-main", "docs"])

    def test_ambiguous_no_signal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cards = Path(tmp) / "cards"
            code_dir = cards / "DOP-1"
            code_dir.mkdir(parents=True)
            (code_dir / "project.md").write_text("# only api work\n", encoding="utf-8")
            payload = {
                "repos": ["api-main"],
                "sources": {"api-main": ["always"]},
            }
            amb, reason = is_ambiguous(payload, cards, "DOP-1")
            self.assertTrue(amb)
            self.assertEqual(reason, "no_prs_or_branch")

    def test_not_ambiguous_api_pr(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cards = Path(tmp) / "cards"
            code_dir = cards / "DOP-2"
            code_dir.mkdir(parents=True)
            (code_dir / "project.md").write_text("# api only\n", encoding="utf-8")
            payload = {
                "repos": ["api-main"],
                "sources": {"api-main": ["always", "prs"]},
            }
            amb, reason = is_ambiguous(payload, cards, "DOP-2")
            self.assertFalse(amb)
            self.assertEqual(reason, "api_only_clear")

    def test_ambiguous_keywords_without_signal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cards = Path(tmp) / "cards"
            code_dir = cards / "DOP-3"
            code_dir.mkdir(parents=True)
            (code_dir / "project.md").write_text(
                "Precisa alterar o management (Vue) no olie-fronts.\n",
                encoding="utf-8",
            )
            payload = {
                "repos": ["api-main"],
                "sources": {"api-main": ["always"]},
            }
            amb, reason = is_ambiguous(payload, cards, "DOP-3")
            self.assertTrue(amb)
            self.assertEqual(reason, "keywords_without_signal")

    def test_should_run_llm_modes(self) -> None:
        payload = {"repos": ["api-main", "docs"], "sources": {}}
        with tempfile.TemporaryDirectory() as tmp:
            cards = Path(tmp) / "cards"
            (cards / "DOP-4").mkdir(parents=True)
            run, reason = should_run_llm(payload, cards, "DOP-4", mode="off")
            self.assertFalse(run)
            self.assertEqual(reason, "disabled")
            run, reason = should_run_llm(payload, cards, "DOP-4", mode="force")
            self.assertTrue(run)
            self.assertEqual(reason, "forced")
            run, reason = should_run_llm(payload, cards, "DOP-4", mode="auto")
            self.assertFalse(run)
            self.assertEqual(reason, "has_extra_repos")

    def test_extract_repos_from_llm_text(self) -> None:
        self.assertEqual(
            extract_repos_from_llm_text(
                'Here:\n```json\n{"repos":["olie-fronts","api-main"]}\n```\n'
            ),
            ["api-main", "olie-fronts"],
        )
        self.assertEqual(
            extract_repos_from_llm_text('{"repos":["docs","nope"]}'),
            ["api-main", "docs"],
        )

    def test_production_review_stage_and_workspace_mode(self) -> None:
        self.assertTrue(is_production_review_stage("Revisão produção"))
        self.assertTrue(is_production_review_stage("Revisão de produção"))
        self.assertFalse(is_production_review_stage("QA/CR"))
        self.assertFalse(is_production_review_stage(None))

        with tempfile.TemporaryDirectory() as tmp:
            cards = Path(tmp) / "cards"
            code_dir = cards / "DOP-9"
            code_dir.mkdir(parents=True)
            self.assertEqual(workspace_mode_for_card(cards, "DOP-9"), "product")
            self.assertFalse(is_production_review_card(cards, "DOP-9"))

            (code_dir / "project.slim.json").write_text(
                json.dumps(
                    {
                        "project": {
                            "funnel_steps": [
                                {
                                    "id": 1454,
                                    "name": "Revisão produção",
                                    "catalog_name": "Revisão produção",
                                }
                            ]
                        }
                    }
                ),
                encoding="utf-8",
            )
            self.assertTrue(is_production_review_card(cards, "dop-9"))
            self.assertEqual(workspace_mode_for_card(cards, "DOP-9"), "meta-only")

            (code_dir / "project.slim.json").write_text(
                json.dumps(
                    {
                        "project": {
                            "funnel_steps": [
                                {"id": 1452, "name": "QA/CR", "catalog_name": "QA/CR"}
                            ]
                        }
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(workspace_mode_for_card(cards, "DOP-9"), "product")


if __name__ == "__main__":
    unittest.main()

