# resolve_repo_dir: Televisão/Locav fall back to GIT_ROOT when card worktree
# has no product clones (host-card TV mounts live ~/git/televisao/*).

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.run import _tv_e2e_urls, changed_paths, resolve_repo_dir


class ResolveRepoDirTest(unittest.TestCase):
    def test_televisao_falls_back_to_git_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            wt.mkdir()
            live = root / "git" / "televisao" / "televisao-front"
            live.mkdir(parents=True)
            (live / ".git").mkdir()
            with mock.patch.dict(os.environ, {"GIT_ROOT": str(root / "git")}):
                got = resolve_repo_dir("televisao", wt, "televisao-front", "biome")
            self.assertEqual(got, live)

    def test_opbed_falls_back_to_git_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            wt.mkdir()
            live = root / "git" / "opbed" / "opbed-frontend"
            live.mkdir(parents=True)
            (live / ".git").mkdir()
            with mock.patch.dict(os.environ, {"GIT_ROOT": str(root / "git")}):
                got = resolve_repo_dir("opbed", wt, "opbed-frontend", "opbed_front")
            self.assertEqual(got, live)

    def test_card_worktree_wins(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            card = wt / "televisao-front"
            card.mkdir(parents=True)
            (card / ".git").mkdir()
            live = root / "git" / "televisao" / "televisao-front"
            live.mkdir(parents=True)
            (live / ".git").mkdir()
            with mock.patch.dict(os.environ, {"GIT_ROOT": str(root / "git")}):
                got = resolve_repo_dir("televisao", wt, "televisao-front", "biome")
            self.assertEqual(got, card)

    def test_tv_e2e_prefers_card_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            wt.mkdir()
            live = root / "git" / "televisao" / "televisao-front-e2e"
            live.mkdir(parents=True)
            (live / "package.json").write_text("{}", encoding="utf-8")
            meta = wt / "git" / "televisao" / "televisao-front-e2e"
            meta.mkdir(parents=True)
            (meta / "package.json").write_text("{}", encoding="utf-8")
            with mock.patch.dict(os.environ, {"GIT_ROOT": str(root / "git")}):
                got = resolve_repo_dir(
                    "televisao", wt, "televisao-front-e2e", "e2e_tv_front"
                )
            self.assertEqual(got, meta)

    def test_changed_paths_ignores_parent_meta_git(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Fake meta-repo with nested package-only e2e (no .git of its own).
            (root / ".git").mkdir()
            e2e = root / "televisao" / "televisao-front-e2e"
            e2e.mkdir(parents=True)
            (e2e / "package.json").write_text("{}", encoding="utf-8")
            paths, err = changed_paths(e2e, "main", base_required=False)
            self.assertIsNone(err)
            self.assertEqual(paths, [])

    def test_tv_e2e_urls_prefer_card_dns(self) -> None:
        meta = {
            "front_url": "http://127.0.0.1:24901",
            "api_url": "http://127.0.0.1:24900",
            "front_dns": "http://devframe.tv-16.olie.localhost",
            "api_dns": "http://api.tv-16.olie.localhost",
        }
        base, api = _tv_e2e_urls(meta, "televisao-front-e2e")
        self.assertEqual(base, "http://devframe.tv-16.olie.localhost")
        self.assertEqual(api, "http://api.tv-16.olie.localhost")

    def test_tv_meet_e2e_url_uses_card_port(self) -> None:
        meta = {"port_base": 28000}
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("E2E_BASE_URL", None)
            base, _api = _tv_e2e_urls(meta, "televisao-meet-front-e2e")
        self.assertEqual(base, "http://127.0.0.1:28002")


if __name__ == "__main__":
    unittest.main()
