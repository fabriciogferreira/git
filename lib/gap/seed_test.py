#!/usr/bin/env python3
"""Gap seed collects Pest + front + private suite tests from every card repo."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType


def _load_seed() -> ModuleType:
    path = Path(__file__).resolve().parent / "seed.py"
    spec = importlib.util.spec_from_file_location("workvm_gap_seed_testmod", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


seed = _load_seed()


def _git(cwd: Path, *args: str) -> str:
    return subprocess.check_output(
        [
            "git",
            "-C",
            str(cwd),
            "-c",
            "user.name=Gap Test",
            "-c",
            "user.email=gap@example.test",
            *args,
        ],
        text=True,
    ).strip()


def _init_repo(path: Path, branch: str) -> None:
    path.mkdir(parents=True, exist_ok=True)
    _git(path, "init", "-b", branch)
    (path / "README.md").write_text("init\n", encoding="utf-8")
    _git(path, "add", "README.md")
    _git(path, "commit", "-m", "init")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class GapSeedTest(unittest.TestCase):
    def test_extract_titles_pest_vitest_playwright(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            php = Path(tmp) / "FooTest.php"
            php.write_text(
                "<?php\nit('creates a funnel', function () {});\n"
                "describe('tags', function () {});\n",
                encoding="utf-8",
            )
            titles = {t["title"] for t in seed.extract_titles(php)}
            self.assertIn("creates a funnel", titles)
            self.assertIn("tags", titles)

            spec = Path(tmp) / "funnel.spec.ts"
            spec.write_text(
                "test.describe('funnel config', () => {\n"
                "  test('saves rest routes', async () => {})\n"
                "})\n",
                encoding="utf-8",
            )
            titles = {t["title"] for t in seed.extract_titles(spec)}
            self.assertIn("funnel config", titles)
            self.assertIn("saves rest routes", titles)

    def test_collects_every_repo_and_front_only_is_ready(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            api = wt / "api-main"
            fronts = wt / "olie-fronts"
            meta = wt / "git"
            spec = meta / "olie" / "cards" / "DOP-1"
            out = root / "out"

            _init_repo(api, "develop")
            _write(api / "app" / "Foo.php", "<?php\nclass Foo {}\n")
            _git(api, "add", "app/Foo.php")
            _git(api, "commit", "-m", "app")
            _git(api, "checkout", "-b", "feature/DOP-1")

            _init_repo(fronts, "develop")
            _git(fronts, "checkout", "-b", "feature/DOP-1")
            _write(
                fronts / "packages" / "management" / "src" / "funnelSave.ts",
                "export const save = () => 1\n",
            )
            _write(
                fronts / "packages" / "management" / "src" / "funnelSave.test.mjs",
                "import test from 'node:test'\n"
                "test('front smoke saves funnel', () => {})\n",
            )

            _init_repo(meta, "main")
            spec.mkdir(parents=True)
            _write(spec / "project.md", "# DOP-1\nSave funnel via REST.\n")
            _write(
                meta / "olie" / "olie-front-tests" / "unit" / "funnelSaveRest.test.ts",
                "describe('funnelSaveRest', () => {\n"
                "  it('posts steps', () => {})\n"
                "})\n",
            )
            _write(
                meta
                / "olie"
                / "olie-front-tests"
                / "tests"
                / "features"
                / "funnel.spec.ts",
                "test.describe('funnel rest', () => {\n"
                "  test('creates funnel with step', async () => {})\n"
                "})\n",
            )
            _write(meta / "olie" / "prompts" / "workflow.md", "prompt only\n")

            data = seed.build(
                project="olie",
                code="DOP-1",
                api_main=api,
                spec_dir=spec,
                out_dir=out,
                worktree=wt,
            )

            self.assertEqual(data["status"], "ready")
            repos = {r["name"]: r for r in data["repos"]}
            self.assertGreater(repos["olie-fronts"]["changed_count"], 0)
            self.assertGreater(repos["olie-front-tests"]["changed_count"], 0)
            self.assertEqual(repos["api-main"]["changed_count"], 0)

            by_repo = {}
            for item in data["tests"]:
                by_repo.setdefault(item["repo"], []).append(item)

            self.assertIn("olie-fronts", by_repo)
            self.assertEqual(
                by_repo["olie-fronts"][0]["path"],
                "packages/management/src/funnelSave.test.mjs",
            )
            self.assertIn(
                "front smoke saves funnel",
                {t["title"] for t in by_repo["olie-fronts"][0]["titles"]},
            )

            suite_paths = {t["path"] for t in by_repo["olie-front-tests"]}
            self.assertIn("unit/funnelSaveRest.test.ts", suite_paths)
            self.assertIn("tests/features/funnel.spec.ts", suite_paths)
            kinds = {t["kind"] for t in by_repo["olie-front-tests"]}
            self.assertIn("vitest", kinds)
            self.assertIn("playwright", kinds)

            dumped = json.loads((out / "latest.json").read_text(encoding="utf-8"))
            self.assertEqual(dumped["status"], "ready")
            self.assertTrue(any(t.get("repo") == "olie-front-tests" for t in dumped["tests"]))

    def test_olie_collects_nested_private_suite_clone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            api = wt / "api-main"
            meta = wt / "git"
            suite = meta / "olie" / "olie-front-tests"
            spec = meta / "olie" / "cards" / "DOP-4"
            out = root / "out"

            _init_repo(api, "develop")
            _init_repo(meta, "main")
            _write(meta / ".gitignore", "olie/*\n")
            spec.mkdir(parents=True)
            _write(spec / "project.md", "# DOP-4\nSave funnel via REST.\n")

            _init_repo(suite, "main")
            _write(suite / "playwright.config.ts", "export default {}\n")
            _git(suite, "add", "playwright.config.ts")
            _git(suite, "commit", "-m", "suite base")
            _git(suite, "checkout", "-b", "feature/DOP-4")
            _write(
                suite / "unit" / "funnelSaveRest.test.ts",
                "describe('funnelSaveRest', () => {\n"
                "  it('posts nested steps', () => {})\n"
                "})\n",
            )
            _write(
                suite / "tests" / "features" / "funnel.spec.ts",
                "test.describe('funnel rest', () => {\n"
                "  test('creates nested funnel', async () => {})\n"
                "})\n",
            )
            _git(suite, "add", "unit/funnelSaveRest.test.ts", "tests/features/funnel.spec.ts")
            _git(suite, "commit", "-m", "funnel tests")

            data = seed.build(
                project="olie",
                code="DOP-4",
                api_main=api,
                spec_dir=spec,
                out_dir=out,
                worktree=wt,
            )

            self.assertEqual(data["status"], "ready")
            repos = {r["name"]: r for r in data["repos"]}
            self.assertGreater(repos["olie-front-tests"]["changed_count"], 0)
            self.assertEqual(repos["olie-front-tests"]["root"], str(suite))

            by_repo: dict[str, list] = {}
            for item in data["tests"]:
                by_repo.setdefault(item["repo"], []).append(item)
            suite_paths = {t["path"] for t in by_repo["olie-front-tests"]}
            self.assertIn("unit/funnelSaveRest.test.ts", suite_paths)
            self.assertIn("tests/features/funnel.spec.ts", suite_paths)
            titles = {
                title["title"]
                for item in by_repo["olie-front-tests"]
                for title in item["titles"]
            }
            self.assertIn("posts nested steps", titles)
            self.assertIn("creates nested funnel", titles)

    def test_backend_pest_still_listed_with_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            api = wt / "api-main"
            spec = wt / "git" / "olie" / "cards" / "DOP-2"
            _init_repo(api, "develop")
            _git(api, "checkout", "-b", "feature/DOP-2")
            _write(api / "app" / "Bar.php", "<?php\nclass Bar {}\n")
            _write(
                api / "tests" / "Feature" / "BarTest.php",
                "<?php\nit('bars the frame', function () {});\n",
            )
            spec.mkdir(parents=True)
            _write(spec / "project.md", "# DOP-2\n")

            data = seed.build(
                project="olie",
                code="DOP-2",
                api_main=api,
                spec_dir=spec,
                out_dir=root / "out",
                worktree=wt,
            )
            self.assertEqual(data["status"], "ready")
            pest = [t for t in data["tests"] if t["repo"] == "api-main"]
            self.assertEqual(len(pest), 1)
            self.assertEqual(pest[0]["path"], "tests/Feature/BarTest.php")
            self.assertEqual(pest[0]["kind"], "pest")
            self.assertIn("bars the frame", {t["title"] for t in pest[0]["titles"]})
            self.assertIn("app/Bar.php", data["app_files"])

    def test_meta_prompt_only_is_empty(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            api = wt / "api-main"
            meta = wt / "git"
            spec = meta / "olie" / "cards" / "DOP-3"
            _init_repo(api, "develop")
            _init_repo(meta, "main")
            spec.mkdir(parents=True)
            _write(spec / "project.md", "# DOP-3\n")
            _write(meta / "olie" / "prompts" / "workflow.md", "changed prompt\n")

            data = seed.build(
                project="olie",
                code="DOP-3",
                api_main=api,
                spec_dir=spec,
                out_dir=root / "out",
                worktree=wt,
            )
            self.assertEqual(data["status"], "empty")
            self.assertEqual(data["tests"], [])

    def test_locav_collects_pest_and_cypress(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            api = wt / "LocavApi"
            front = wt / "locav-front"
            spec = wt / "git" / "locav" / "cards" / "LCV-1"
            _init_repo(api, "preview")
            _git(api, "checkout", "-b", "feature/LCV-1")
            _write(api / "app" / "Order.php", "<?php\nclass Order {}\n")
            _write(
                api / "tests" / "Feature" / "OrderTest.php",
                "<?php\nit('creates an order', function () {});\n",
            )
            _init_repo(front, "preview")
            _git(front, "checkout", "-b", "feature/LCV-1")
            _write(front / "src" / "orders.ts", "export const n = 1\n")
            _write(
                front / "cypress" / "e2e" / "order" / "order-crud.cy.ts",
                "describe('order crud', () => {\n"
                "  it('creates an order from the UI', () => {})\n"
                "})\n",
            )
            _write(
                front / "src" / "utils" / "mask.test.ts",
                "it('masks money', () => {})\n",
            )
            spec.mkdir(parents=True)
            _write(spec / "project.md", "# LCV-1\n")

            data = seed.build(
                project="locav",
                code="LCV-1",
                api_main=api,
                spec_dir=spec,
                out_dir=root / "out",
                worktree=wt,
            )
            self.assertEqual(data["status"], "ready")
            by_repo = {}
            for item in data["tests"]:
                by_repo.setdefault(item["repo"], []).append(item)
            self.assertEqual(by_repo["LocavApi"][0]["kind"], "pest")
            kinds = {t["kind"] for t in by_repo["locav-front"]}
            paths = {t["path"] for t in by_repo["locav-front"]}
            self.assertIn("cypress", kinds)
            self.assertIn("unit", kinds)
            self.assertIn("cypress/e2e/order/order-crud.cy.ts", paths)
            self.assertIn("src/utils/mask.test.ts", paths)

    def test_locav_front_only_is_ready(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            api = wt / "LocavApi"
            front = wt / "locav-front"
            spec = wt / "git" / "locav" / "cards" / "LCV-2"
            _init_repo(api, "preview")
            _init_repo(front, "preview")
            _write(front / "src" / "page.ts", "export {}\n")
            spec.mkdir(parents=True)
            _write(spec / "project.md", "# LCV-2\n")

            data = seed.build(
                project="locav",
                code="LCV-2",
                api_main=api,
                spec_dir=spec,
                out_dir=root / "out",
                worktree=wt,
            )
            self.assertEqual(data["status"], "ready")
            self.assertEqual(data["tests"], [])
            fronts = next(r for r in data["repos"] if r["name"] == "locav-front")
            self.assertGreater(fronts["changed_count"], 0)

    def test_televisao_collects_front_tsx_and_playwright(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            api = wt / "televisao-api"
            front = wt / "televisao-front"
            meet = wt / "televisao-meet-core"
            e2e = wt / "git" / "televisao" / "televisao-front-e2e"
            spec = wt / "git" / "televisao" / "cards" / "TV-1"
            _init_repo(api, "preview")
            _init_repo(front, "preview")
            _write(
                front / "tests" / "clinics" / "runtime.test.tsx",
                "it('renders clinic runtime', () => {})\n",
            )
            _init_repo(meet, "preview")
            _write(meet / "room-binding.test.ts", "it('binds the room', () => {})\n")
            _init_repo(e2e, "main")
            _write(
                e2e / "tests" / "auth.smoke.spec.ts",
                "test('logs in', async () => {})\n",
            )
            _write(
                e2e / "unit" / "utils" / "formatLocalDateTime.test.ts",
                "it('formats local wall-clock', () => {})\n",
            )
            spec.mkdir(parents=True)
            _write(spec / "project.md", "# TV-1\n")

            data = seed.build(
                project="televisao",
                code="TV-1",
                api_main=api,
                spec_dir=spec,
                out_dir=root / "out",
                worktree=wt,
            )
            self.assertEqual(data["status"], "ready")
            by_repo = {}
            for item in data["tests"]:
                by_repo.setdefault(item["repo"], []).append(item)
            self.assertIn("televisao-front", by_repo)
            self.assertEqual(
                by_repo["televisao-front"][0]["path"],
                "tests/clinics/runtime.test.tsx",
            )
            self.assertIn("televisao-meet-core", by_repo)
            self.assertEqual(
                by_repo["televisao-meet-core"][0]["path"],
                "room-binding.test.ts",
            )
            self.assertIn("televisao-front-e2e", by_repo)
            kinds = {t["kind"] for t in by_repo["televisao-front-e2e"]}
            self.assertIn("playwright", kinds)
            self.assertIn("vitest", kinds)
            paths = {t["path"] for t in by_repo["televisao-front-e2e"]}
            self.assertIn("tests/auth.smoke.spec.ts", paths)
            self.assertIn("unit/utils/formatLocalDateTime.test.ts", paths)

    def test_opbed_collects_pest_and_front_without_card_spec(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wt = root / "worktree"
            api = wt / "opbed-backend"
            front = wt / "opbed-frontend"
            spec = wt / "git" / "opbed"
            _init_repo(api, "main")
            _write(api / "app" / "Wallet.php", "<?php\nclass Wallet {}\n")
            _write(
                api / "tests" / "Feature" / "WalletTest.php",
                "<?php\nit('saves a wallet color', function () {});\n",
            )
            _init_repo(front, "main")
            _write(front / "src" / "wallet.ts", "export const n = 1\n")
            _write(
                front / "src" / "tests" / "wallet.test.ts",
                "it('shows wallet color', () => {})\n",
            )
            _write(
                front / "tests" / "e2e" / "wallet" / "saves-color.spec.ts",
                "test('saves wallet color', async () => {})\n",
            )
            spec.mkdir(parents=True)

            data = seed.build(
                project="opbed",
                code="opbed",
                api_main=api,
                spec_dir=spec,
                out_dir=root / "out",
                worktree=wt,
            )
            self.assertEqual(data["status"], "ready")
            self.assertIn("{{ feature }}", data["requirements"]["project_excerpt"])
            by_repo: dict[str, list] = {}
            for item in data["tests"]:
                by_repo.setdefault(item["repo"], []).append(item)
            self.assertEqual(by_repo["opbed-backend"][0]["kind"], "pest")
            kinds = {t["kind"] for t in by_repo["opbed-frontend"]}
            paths = {t["path"] for t in by_repo["opbed-frontend"]}
            self.assertIn("unit", kinds)
            self.assertIn("playwright", kinds)
            self.assertIn("src/tests/wallet.test.ts", paths)
            self.assertIn("tests/e2e/wallet/saves-color.spec.ts", paths)


if __name__ == "__main__":
    unittest.main()
