#!/usr/bin/env python3
"""Unit tests for host-card Concluído purge helpers."""

from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from host_card_purge_done import (
    card_dirty_repos,
    concluido_entered_at,
    days_since,
    list_local_funnel_cards,
    parse_iso,
)


class PurgeDoneTest(unittest.TestCase):
    def test_days_since(self) -> None:
        now = datetime(2026, 12, 9, tzinfo=timezone.utc)
        then = now - timedelta(days=14, hours=3)
        self.assertEqual(days_since(then, now), 14)

    def test_parse_iso_space(self) -> None:
        dt = parse_iso("2026-11-27 13:03:19")
        assert dt is not None
        self.assertEqual(dt.day, 27)

    def test_concluido_entered_at_olie(self) -> None:
        project = {
            "updated_at": "2026-12-01T00:00:00Z",
            "funnel_steps": [
                {
                    "id": 1455,
                    "name": "Concluído",
                    "pivot": {"created_at": "2026-11-20T12:00:00.000000Z"},
                }
            ],
        }
        entered = concluido_entered_at(project, "olie")
        assert entered is not None
        self.assertEqual(entered.day, 20)

    def test_not_concluido(self) -> None:
        project = {
            "funnel_steps": [
                {"id": 1450, "name": "Em progresso", "pivot": {"created_at": "2026-11-20T12:00:00Z"}}
            ]
        }
        self.assertIsNone(concluido_entered_at(project, "olie"))

    def test_list_local_and_dirty(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            card = root / "olie" / "olie-dop-1"
            (card / "worktree" / "api-main").mkdir(parents=True)
            meta = card / "meta.json"
            meta.write_text(
                '{"project":"olie","code":"DOP-1","id":"olie-dop-1"}',
                encoding="utf-8",
            )
            cards = list_local_funnel_cards(root)
            self.assertEqual(cards, [("olie", "DOP-1", card)])
            # no .git → not dirty
            self.assertEqual(card_dirty_repos(card), [])


if __name__ == "__main__":
    unittest.main()
