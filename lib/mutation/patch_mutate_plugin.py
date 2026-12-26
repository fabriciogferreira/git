#!/usr/bin/env python3
"""Reapply the WorkVM change-set filter onto pest-plugin-mutate.

Composer install restores the stock MutationTestRunner. Mutation calls this
against the vendor Pest will load, so the JSON line filter survives reinstall
and is present on every card. Unknown plugin structure aborts.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

RUNNER_REL = Path("pestphp/pest-plugin-mutate/src/Tester/MutationTestRunner.php")

STOCK_COVERAGE_TAIL = """            return 1;
        }

        $this->clearCacheIfPluginVersionChanged();
"""

PATCHED_COVERAGE_TAIL = """            return 1;
        }

        $changedLinesError = $this->workvmChangedLinesError();
        if ($changedLinesError !== null) {
            Container::getInstance()->get(Printer::class)->reportError($changedLinesError); // @phpstan-ignore-line

            return 1;
        }

        $this->clearCacheIfPluginVersionChanged();
"""

STOCK_COVERED_TAIL = """                $linesToMutate = array_keys($coveredLines[$file->getRealPath()]);
            }

            foreach ($generator->generate(
"""

PATCHED_COVERED_TAIL = """                $linesToMutate = array_keys($coveredLines[$file->getRealPath()]);
            }

            $changedLines = $this->workvmChangedLinesForFile($file->getRealPath());
            if ($changedLines !== null) {
                if ($changedLines === []) {
                    continue;
                }

                $linesToMutate = $linesToMutate === []
                    ? $changedLines
                    : array_values(array_intersect($linesToMutate, $changedLines));

                if ($linesToMutate === []) {
                    continue;
                }
            }

            foreach ($generator->generate(
"""

STOCK_HELPER_ANCHOR = """        return false;
    }

    private function clearCacheIfPluginVersionChanged(): void
"""

PATCHED_HELPERS = r'''        return false;
    }


    /**
     * WorkVM: when the JSON env is set, mutation stays on change-set lines.
     * Missing/invalid JSON aborts. Env unset keeps stock Pest.
     */
    private function workvmChangedLinesError(): ?string
    {
        $jsonPath = getenv('WORKVM_MUTATION_CHANGED_LINES') ?: '';
        if ($jsonPath === '') {
            return null;
        }

        if (! is_file($jsonPath)) {
            return 'WORKVM_MUTATION_CHANGED_LINES ausente: '.$jsonPath.'; abortando mutation.';
        }

        $raw = file_get_contents($jsonPath);
        if ($raw === false) {
            return 'WORKVM_MUTATION_CHANGED_LINES ilegível: '.$jsonPath.'; abortando mutation.';
        }

        $decoded = json_decode($raw, true);
        if (! is_array($decoded) || array_is_list($decoded)) {
            return 'WORKVM_MUTATION_CHANGED_LINES inválido: '.$jsonPath.'; abortando mutation.';
        }

        foreach ($decoded as $path => $lines) {
            if (! is_string($path) || $path === '' || ! is_array($lines) || array_is_list($lines) === false) {
                return 'WORKVM_MUTATION_CHANGED_LINES inválido: '.$jsonPath.'; abortando mutation.';
            }
            foreach ($lines as $line) {
                if (! is_int($line) || $line < 1) {
                    return 'WORKVM_MUTATION_CHANGED_LINES inválido: '.$jsonPath.'; abortando mutation.';
                }
            }
        }

        return null;
    }

    /**
     * WorkVM: restrict mutation to change-set lines when the JSON env is set.
     * Null = env unset (stock Pest). Empty list = file not in the change-set.
     * Call only after workvmChangedLinesError() is null.
     *
     * @return list<int>|null
     */
    private function workvmChangedLinesForFile(string $realPath): ?array
    {
        $jsonPath = getenv('WORKVM_MUTATION_CHANGED_LINES') ?: '';
        if ($jsonPath === '') {
            return null;
        }

        static $map = null;
        if ($map === null) {
            $decoded = json_decode((string) file_get_contents($jsonPath), true);
            $map = is_array($decoded) ? $decoded : [];
        }

        $root = rtrim(str_replace('\\', '/', getcwd() ?: ''), '/');
        $normalized = str_replace('\\', '/', $realPath);
        $rel = str_starts_with($normalized, $root.'/')
            ? substr($normalized, strlen($root) + 1)
            : $normalized;

        if (! array_key_exists($rel, $map) || ! is_array($map[$rel])) {
            return [];
        }

        return array_values(array_map(intval(...), $map[$rel]));
    }

    private function clearCacheIfPluginVersionChanged(): void
'''

REQUIRED_MARKERS = (
    "function workvmChangedLinesError",
    "function workvmChangedLinesForFile",
    "$changedLinesError = $this->workvmChangedLinesError();",
    "array_intersect($linesToMutate, $changedLines)",
    "WORKVM_MUTATION_CHANGED_LINES",
    "abortando mutation.",
)


def runner_path(vendor: Path) -> Path:
    return vendor / RUNNER_REL


def is_fully_patched(text: str) -> bool:
    return all(marker in text for marker in REQUIRED_MARKERS)


def patch_runner_text(text: str) -> str:
    if is_fully_patched(text):
        return text
    if "workvmChangedLines" in text:
        raise ValueError("MutationTestRunner.php com patch WorkVM incompleto")
    missing = [
        name
        for name, block in (
            ("coverage", STOCK_COVERAGE_TAIL),
            ("covered-only", STOCK_COVERED_TAIL),
            ("helpers", STOCK_HELPER_ANCHOR),
        )
        if block not in text
    ]
    if missing:
        raise ValueError(
            "MutationTestRunner.php sem âncoras stock: " + ", ".join(missing)
        )
    patched = text.replace(STOCK_COVERAGE_TAIL, PATCHED_COVERAGE_TAIL, 1)
    patched = patched.replace(STOCK_COVERED_TAIL, PATCHED_COVERED_TAIL, 1)
    patched = patched.replace(STOCK_HELPER_ANCHOR, PATCHED_HELPERS, 1)
    if not is_fully_patched(patched):
        raise ValueError("MutationTestRunner.php patch incompleto após replace")
    return patched


def patch_vendor(vendor: Path) -> str:
    path = runner_path(vendor)
    if not path.is_file():
        raise FileNotFoundError(f"plugin mutate ausente: {path}")
    original = path.read_text(encoding="utf-8")
    if is_fully_patched(original):
        return "already"
    patched = patch_runner_text(original)
    tmp = path.with_suffix(path.suffix + ".workvm-tmp")
    tmp.write_text(patched, encoding="utf-8")
    tmp.replace(path)
    return "patched"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vendor", required=True)
    args = parser.parse_args(argv)
    vendor = Path(args.vendor)
    try:
        status = patch_vendor(vendor)
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"{status} vendor={vendor}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
