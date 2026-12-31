#!/usr/bin/env python3
"""Reapply WorkVM pest-plugin-mutate patches.

Composer install restores the stock plugin. Mutation calls this against the
vendor Pest will load, so the JSON line filter and the serial covering timeout
survive reinstall and are present on every card. Supports mutate plugin v4 and
v5. Unknown plugin structure aborts.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

RUNNER_REL = Path("pestphp/pest-plugin-mutate/src/Tester/MutationTestRunner.php")
MUTATION_TEST_REL = Path("pestphp/pest-plugin-mutate/src/MutationTest.php")
TELEMETRY_REL = Path("pestphp/pest-plugin-mutate/src/Repositories/TelemetryRepository.php")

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

STOCK_COVERED_LINES_HOOK = """        $coveredLines = $this->coveredLines($coverageData);

        $files = FileFinder::files($this->getConfiguration()->paths, $this->getConfiguration()->pathsToIgnore);
"""

PATCHED_COVERED_LINES_HOOK = """        $coveredLines = $this->coveredLines($coverageData);

        $serialCoveringError = $this->workvmMeasureSerialCoveringFiles($coveredLines);
        if ($serialCoveringError !== null) {
            Container::getInstance()->get(Printer::class)->reportError($serialCoveringError); // @phpstan-ignore-line

            return 1;
        }

        $files = FileFinder::files($this->getConfiguration()->paths, $this->getConfiguration()->pathsToIgnore);
"""

STOCK_COVERED_LINES_HOOK_V4 = """        $coveredLines = array_map(fn (array $lines): array => array_filter($lines, fn (?array $tests): bool => $tests !== [] && $tests !== null), $codeCoverage->getData()->lineCoverage());
        $coveredLines = array_filter($coveredLines, fn (array $lines): bool => $lines !== []);

        $files = FileFinder::files($this->getConfiguration()->paths, $this->getConfiguration()->pathsToIgnore);
"""

PATCHED_COVERED_LINES_HOOK_V4 = """        $coveredLines = array_map(fn (array $lines): array => array_filter($lines, fn (?array $tests): bool => $tests !== [] && $tests !== null), $codeCoverage->getData()->lineCoverage());
        $coveredLines = array_filter($coveredLines, fn (array $lines): bool => $lines !== []);

        $serialCoveringError = $this->workvmMeasureSerialCoveringFiles($coveredLines);
        if ($serialCoveringError !== null) {
            Container::getInstance()->get(Printer::class)->reportError($serialCoveringError); // @phpstan-ignore-line

            return 1;
        }

        $files = FileFinder::files($this->getConfiguration()->paths, $this->getConfiguration()->pathsToIgnore);
"""

STOCK_RUNNER_USE_COVERAGE = """use SebastianBergmann\\CodeCoverage\\Data\\ProcessedCodeCoverageData;
"""

PATCHED_RUNNER_USE_COVERAGE = """use SebastianBergmann\\CodeCoverage\\Data\\ProcessedCodeCoverageData;
use Symfony\\Component\\Process\\Process;
"""

STOCK_RUNNER_USE_COVERAGE_V4 = """use SebastianBergmann\\CodeCoverage\\CodeCoverage;
"""

PATCHED_RUNNER_USE_COVERAGE_V4 = """use SebastianBergmann\\CodeCoverage\\CodeCoverage;
use Symfony\\Component\\Process\\Process;
"""

STOCK_SERIAL_HELPER_ANCHOR = """    private function clearCacheIfPluginVersionChanged(): void
"""

PATCHED_SERIAL_HELPERS = r'''    /**
     * WorkVM: measure serial duration of each covering test file.
     * Mutant children run those tests without --parallel, so the timeout
     * cannot use the parallel suite wall.
     *
     * @param  array<string, array<int, array<int, string>>>  $coveredLines
     */
    private function workvmMeasureSerialCoveringFiles(array $coveredLines): ?string
    {
        $files = [];
        foreach ($coveredLines as $lines) {
            foreach ($lines as $tests) {
                foreach ($tests as $testId) {
                    $file = $this->workvmTestFileFromCoverageId($testId);
                    if ($file === null) {
                        return 'cobertura com test id sem arquivo: '.$testId.'; abortando mutation.';
                    }
                    $files[$file] = true;
                }
            }
        }

        $seconds = [];
        foreach (array_keys($files) as $file) {
            $started = microtime(true);
            $process = new Process(
                command: $this->workvmSerialPestCommand($file),
                cwd: getcwd() ?: null,
                timeout: null,
            );
            $process->run();
            if (! $process->isSuccessful()) {
                return 'medida serial falhou em '.$file.'; abortando mutation.';
            }
            $seconds[$file] = microtime(true) - $started;
        }

        /** @var TelemetryRepository $telemetryRepository */
        $telemetryRepository = Container::getInstance()->get(TelemetryRepository::class);
        $telemetryRepository->serialCoveringFileSeconds($seconds);

        return null;
    }

    /**
     * @return list<string>
     */
    private function workvmSerialPestCommand(string $file): array
    {
        $command = [];
        $skipNext = false;
        foreach ($this->originalArguments as $index => $argument) {
            if ($skipNext) {
                $skipNext = false;

                continue;
            }

            if ($index === 0) {
                $command[] = $argument;

                continue;
            }

            if (
                $argument === '--testsuite'
                || $argument === '--filter'
                || $argument === '--path'
                || $argument === '--class'
                || $argument === '--processes'
            ) {
                $skipNext = true;

                continue;
            }

            if (! str_starts_with($argument, '-') && (str_ends_with($argument, '.php') || str_contains($argument, '/'))) {
                continue;
            }

            if (
                str_starts_with($argument, '--coverage')
                || str_starts_with($argument, '--testsuite')
                || str_starts_with($argument, '--filter')
                || str_starts_with($argument, '--path')
                || str_starts_with($argument, '--class')
                || str_starts_with($argument, '--processes')
                || $argument === '--bail'
                || $argument === '--compact'
            ) {
                continue;
            }

            $command[] = $argument;
        }

        if ($command === []) {
            $command[] = 'vendor/bin/pest';
        }

        $command[] = '--compact';
        $command[] = $file;

        return $command;
    }

    private function workvmTestFileFromCoverageId(string $testId): ?string
    {
        $id = str_starts_with($testId, 'P\\') ? substr($testId, 2) : $testId;
        $class = explode('::', $id, 2)[0];
        if (! str_starts_with($class, 'Tests\\')) {
            return null;
        }

        $relative = 'tests/'.str_replace('\\', '/', substr($class, strlen('Tests\\'))).'.php';

        return is_file($relative) ? $relative : null;
    }

    private function clearCacheIfPluginVersionChanged(): void
'''

STOCK_TIMEOUT_METHOD = '''    private function calculateTimeout(): int
    {
        /** @var TelemetryRepository $telemetryRepository */
        $telemetryRepository = Container::getInstance()->get(TelemetryRepository::class);

        $initialTestSuiteDuration = $telemetryRepository->getInitialTestSuiteDuration();

        return (int) ($initialTestSuiteDuration + max(5, $initialTestSuiteDuration * 0.2));
    }
'''

STOCK_TIMEOUT_METHOD_V4 = '''    private function calculateTimeout(): int
    {
        $initialTestSuiteDuration = Container::getInstance()->get(TelemetryRepository::class) // @phpstan-ignore-line
            ->getInitialTestSuiteDuration();

        return (int) ($initialTestSuiteDuration + max(5, $initialTestSuiteDuration * 0.2));
    }
'''

MEASUREMENT_TIMEOUT_METHOD = '''    private function calculateTimeout(): int
    {
        /** @var TelemetryRepository $telemetryRepository */
        $telemetryRepository = Container::getInstance()->get(TelemetryRepository::class);

        $initialTestSuiteDuration = $telemetryRepository->getInitialTestSuiteDuration();

        $stock = (int) ($initialTestSuiteDuration + max(5, $initialTestSuiteDuration * 0.2));

        // Measurement: ceiling from serial UserUpdateTest (116.94s) * 1.5.
        $serialCoveringCeiling = (int) ceil(116.94 * 1.5);

        return max($stock, $serialCoveringCeiling);
    }
'''

PATCHED_TIMEOUT_METHOD = '''    private function calculateTimeout(): int
    {
        /** @var TelemetryRepository $telemetryRepository */
        $telemetryRepository = Container::getInstance()->get(TelemetryRepository::class);

        $initialTestSuiteDuration = $telemetryRepository->getInitialTestSuiteDuration();

        $stock = (int) ($initialTestSuiteDuration + max(5, $initialTestSuiteDuration * 0.2));

        if ($this->serialCoveringSeconds <= 0.0) {
            return $stock;
        }

        return max($stock, (int) ceil($this->serialCoveringSeconds * 1.5));
    }
'''

STOCK_PROCESS_PROP = """    private Process $process;
"""

PATCHED_PROCESS_PROP = """    private Process $process;

    private float $serialCoveringSeconds = 0.0;
"""

STOCK_START_AFTER_FILTERS = """            return false;
        }

        $envs = [
"""

PATCHED_START_AFTER_FILTERS = """            return false;
        }

        $this->serialCoveringSeconds = $this->workvmSerialCoveringSeconds($coveredLines);

        $envs = [
"""

STOCK_TIMEOUT_HELPER_ANCHOR = """    private function calculateTimeout(): int
"""

PATCHED_TIMEOUT_HELPERS = r'''    /**
     * @param  array<string, array<int, array<int, string>>>  $coveredLines
     */
    private function workvmSerialCoveringSeconds(array $coveredLines): float
    {
        /** @var TelemetryRepository $telemetryRepository */
        $telemetryRepository = Container::getInstance()->get(TelemetryRepository::class);
        $fileSeconds = $telemetryRepository->getSerialCoveringFileSeconds();
        if ($fileSeconds === []) {
            return 0.0;
        }

        $files = [];
        foreach (range($this->mutation->startLine, $this->mutation->endLine) as $lineNumber) {
            foreach ($coveredLines[$this->mutation->file->getRealPath()][$lineNumber] ?? [] as $test) {
                $file = $this->workvmTestFileFromCoverageId($test);
                if ($file !== null) {
                    $files[$file] = true;
                }
            }
        }

        $seconds = 0.0;
        foreach (array_keys($files) as $file) {
            $seconds += $fileSeconds[$file] ?? 0.0;
        }

        return $seconds;
    }

    private function workvmTestFileFromCoverageId(string $testId): ?string
    {
        $id = str_starts_with($testId, 'P\\') ? substr($testId, 2) : $testId;
        $class = explode('::', $id, 2)[0];
        if (! str_starts_with($class, 'Tests\\')) {
            return null;
        }

        $relative = 'tests/'.str_replace('\\', '/', substr($class, strlen('Tests\\'))).'.php';

        return is_file($relative) ? $relative : null;
    }

    private function calculateTimeout(): int
'''

STOCK_TELEMETRY_TAIL = """    public function getInitialTestSuiteDuration(): float
    {
        return $this->initialTestSuiteDuration;
    }
}
"""

PATCHED_TELEMETRY_TAIL = """    public function getInitialTestSuiteDuration(): float
    {
        return $this->initialTestSuiteDuration;
    }

    /**
     * @param  array<string, float>  $seconds
     */
    public function serialCoveringFileSeconds(array $seconds): void
    {
        $this->serialCoveringFileSeconds = $seconds;
    }

    /**
     * @return array<string, float>
     */
    public function getSerialCoveringFileSeconds(): array
    {
        return $this->serialCoveringFileSeconds;
    }
}
"""

STOCK_TIMEOUT_CATCH = """        } catch (ProcessTimedOutException) {
            $this->updateResult(MutationTestResult::Timeout);

            Facade::instance()->emitter()->mutationTimedOut($this);

            $this->finish = microtime(true);

            return true;
        }
"""

PATCHED_TIMEOUT_CATCH = """        } catch (ProcessTimedOutException) {
            $this->updateResult(MutationTestResult::Timeout);

            Facade::instance()->emitter()->mutationTimedOut($this);

            $this->finish = microtime(true);

            /** @var \\Pest\\Mutate\\Tester\\MutationTestRunner $mutationTestRunner */
            $mutationTestRunner = Container::getInstance()->get(\\Pest\\Mutate\\Tester\\MutationTestRunner::class);
            $mutationTestRunner->stopExecution();

            Container::getInstance()->get(\\Pest\\Mutate\\Contracts\\Printer::class)->reportError(
                'timeout no mutante '.$this->getId().'; abortando mutation.'
            ); // @phpstan-ignore-line

            return true;
        }
"""

STOCK_FINISH_SUITE = """        Facade::instance()->emitter()->finishMutationSuite($mutationSuite);

        return $this->isMinScoreIsReached($mutationSuite) ? 0 : 1;
"""

PATCHED_FINISH_SUITE = """        Facade::instance()->emitter()->finishMutationSuite($mutationSuite);

        if ($mutationSuite->repository->timedOut() > 0) {
            Container::getInstance()->get(Printer::class)->reportError(
                'mutation com timeout; abortando.'
            ); // @phpstan-ignore-line

            return 1;
        }

        return $this->isMinScoreIsReached($mutationSuite) ? 0 : 1;
"""

STOCK_TELEMETRY_PROP = """    private float $initialTestSuiteDuration;
"""

PATCHED_TELEMETRY_PROP = """    private float $initialTestSuiteDuration;

    /** @var array<string, float> */
    private array $serialCoveringFileSeconds = [];
"""

RUNNER_MARKERS = (
    "function workvmChangedLinesError",
    "function workvmChangedLinesForFile",
    "$changedLinesError = $this->workvmChangedLinesError();",
    "array_intersect($linesToMutate, $changedLines)",
    "WORKVM_MUTATION_CHANGED_LINES",
    "abortando mutation.",
    "function workvmMeasureSerialCoveringFiles",
    "function workvmSerialPestCommand",
    "$serialCoveringError = $this->workvmMeasureSerialCoveringFiles($coveredLines);",
    "use Symfony\\Component\\Process\\Process;",
    "mutation com timeout; abortando.",
    "$mutationSuite->repository->timedOut() > 0",
)

MUTATION_TEST_MARKERS = (
    "function workvmSerialCoveringSeconds",
    "$this->serialCoveringSeconds = $this->workvmSerialCoveringSeconds($coveredLines);",
    "ceil($this->serialCoveringSeconds * 1.5)",
    "timeout no mutante",
    "$mutationTestRunner->stopExecution();",
)

TELEMETRY_MARKERS = (
    "function serialCoveringFileSeconds",
    "function getSerialCoveringFileSeconds",
)


def runner_path(vendor: Path) -> Path:
    return vendor / RUNNER_REL


def mutation_test_path(vendor: Path) -> Path:
    return vendor / MUTATION_TEST_REL


def telemetry_path(vendor: Path) -> Path:
    return vendor / TELEMETRY_REL


def _has_markers(text: str, markers: tuple[str, ...]) -> bool:
    return all(marker in text for marker in markers)


def is_fully_patched(vendor: Path) -> bool:
    runner = runner_path(vendor)
    mutation_test = mutation_test_path(vendor)
    telemetry = telemetry_path(vendor)
    if not runner.is_file() or not mutation_test.is_file() or not telemetry.is_file():
        return False
    return (
        _has_markers(runner.read_text(encoding="utf-8"), RUNNER_MARKERS)
        and _has_markers(mutation_test.read_text(encoding="utf-8"), MUTATION_TEST_MARKERS)
        and _has_markers(telemetry.read_text(encoding="utf-8"), TELEMETRY_MARKERS)
    )


def _replace_once(text: str, old: str, new: str, label: str) -> str:
    if old not in text:
        raise ValueError(f"{label} sem âncora stock")
    return text.replace(old, new, 1)


def patch_runner_text(text: str) -> str:
    patched = text
    if not _has_markers(patched, RUNNER_MARKERS[:6]):
        if "workvmChangedLines" in patched:
            raise ValueError("MutationTestRunner.php com patch WorkVM incompleto")
        missing = [
            name
            for name, block in (
                ("coverage", STOCK_COVERAGE_TAIL),
                ("covered-only", STOCK_COVERED_TAIL),
                ("helpers", STOCK_HELPER_ANCHOR),
            )
            if block not in patched
        ]
        if missing:
            raise ValueError(
                "MutationTestRunner.php sem âncoras stock: " + ", ".join(missing)
            )
        patched = patched.replace(STOCK_COVERAGE_TAIL, PATCHED_COVERAGE_TAIL, 1)
        patched = patched.replace(STOCK_COVERED_TAIL, PATCHED_COVERED_TAIL, 1)
        patched = patched.replace(STOCK_HELPER_ANCHOR, PATCHED_HELPERS, 1)

    if "function workvmSerialPestCommand" not in patched:
        if "function workvmMeasureSerialCoveringFiles" in patched:
            start = patched.find("    /**\n     * WorkVM: measure serial duration of each covering test file.")
            end = patched.find(STOCK_SERIAL_HELPER_ANCHOR)
            if start == -1 or end == -1 or start > end:
                raise ValueError("MutationTestRunner.php com timeout serial incompleto")
            patched = patched[:start] + PATCHED_SERIAL_HELPERS + patched[end + len(STOCK_SERIAL_HELPER_ANCHOR) :]
        else:
            if STOCK_COVERED_LINES_HOOK in patched:
                patched = patched.replace(
                    STOCK_COVERED_LINES_HOOK, PATCHED_COVERED_LINES_HOOK, 1
                )
            elif STOCK_COVERED_LINES_HOOK_V4 in patched:
                patched = patched.replace(
                    STOCK_COVERED_LINES_HOOK_V4, PATCHED_COVERED_LINES_HOOK_V4, 1
                )
            else:
                raise ValueError("MutationTestRunner.php sem âncora stock")
            if "use Symfony\\Component\\Process\\Process;" not in patched:
                if STOCK_RUNNER_USE_COVERAGE in patched:
                    patched = patched.replace(
                        STOCK_RUNNER_USE_COVERAGE, PATCHED_RUNNER_USE_COVERAGE, 1
                    )
                elif STOCK_RUNNER_USE_COVERAGE_V4 in patched:
                    patched = patched.replace(
                        STOCK_RUNNER_USE_COVERAGE_V4, PATCHED_RUNNER_USE_COVERAGE_V4, 1
                    )
                else:
                    raise ValueError("MutationTestRunner.php sem âncora stock")
            patched = _replace_once(
                patched,
                STOCK_SERIAL_HELPER_ANCHOR,
                PATCHED_SERIAL_HELPERS,
                "MutationTestRunner.php",
            )

    if "mutation com timeout; abortando." not in patched:
        patched = _replace_once(
            patched, STOCK_FINISH_SUITE, PATCHED_FINISH_SUITE, "MutationTestRunner.php"
        )

    if not _has_markers(patched, RUNNER_MARKERS):
        raise ValueError("MutationTestRunner.php patch incompleto após replace")
    return patched


def patch_mutation_test_text(text: str) -> str:
    patched = text
    if PATCHED_TIMEOUT_METHOD not in patched:
        if MEASUREMENT_TIMEOUT_METHOD in patched:
            patched = patched.replace(MEASUREMENT_TIMEOUT_METHOD, PATCHED_TIMEOUT_METHOD, 1)
        elif STOCK_TIMEOUT_METHOD in patched:
            patched = patched.replace(STOCK_TIMEOUT_METHOD, PATCHED_TIMEOUT_METHOD, 1)
        elif STOCK_TIMEOUT_METHOD_V4 in patched:
            patched = patched.replace(STOCK_TIMEOUT_METHOD_V4, PATCHED_TIMEOUT_METHOD, 1)
        else:
            raise ValueError("MutationTest.php sem calculateTimeout stock")

    if "private float $serialCoveringSeconds" not in patched:
        patched = _replace_once(
            patched, STOCK_PROCESS_PROP, PATCHED_PROCESS_PROP, "MutationTest.php"
        )
    if "$this->serialCoveringSeconds = $this->workvmSerialCoveringSeconds($coveredLines);" not in patched:
        patched = _replace_once(
            patched, STOCK_START_AFTER_FILTERS, PATCHED_START_AFTER_FILTERS, "MutationTest.php"
        )
    if "function workvmSerialCoveringSeconds" not in patched:
        patched = _replace_once(
            patched,
            STOCK_TIMEOUT_HELPER_ANCHOR,
            PATCHED_TIMEOUT_HELPERS,
            "MutationTest.php",
        )
    if "timeout no mutante" not in patched:
        patched = _replace_once(
            patched, STOCK_TIMEOUT_CATCH, PATCHED_TIMEOUT_CATCH, "MutationTest.php"
        )

    if not _has_markers(patched, MUTATION_TEST_MARKERS):
        raise ValueError("MutationTest.php patch incompleto após replace")
    return patched


def patch_telemetry_text(text: str) -> str:
    patched = text
    if "function getSerialCoveringFileSeconds" not in patched:
        if "serialCoveringFileSeconds" in patched:
            raise ValueError("TelemetryRepository.php com patch WorkVM incompleto")
        patched = _replace_once(
            patched, STOCK_TELEMETRY_PROP, PATCHED_TELEMETRY_PROP, "TelemetryRepository.php"
        )
        patched = _replace_once(
            patched, STOCK_TELEMETRY_TAIL, PATCHED_TELEMETRY_TAIL, "TelemetryRepository.php"
        )
    if not _has_markers(patched, TELEMETRY_MARKERS):
        raise ValueError("TelemetryRepository.php patch incompleto após replace")
    return patched


def _write_if_changed(path: Path, original: str, patched: str) -> bool:
    if patched == original:
        return False
    tmp = path.with_suffix(path.suffix + ".workvm-tmp")
    tmp.write_text(patched, encoding="utf-8")
    tmp.replace(path)
    return True


def patch_vendor(vendor: Path) -> str:
    runner = runner_path(vendor)
    mutation_test = mutation_test_path(vendor)
    telemetry = telemetry_path(vendor)
    missing = [str(path) for path in (runner, mutation_test, telemetry) if not path.is_file()]
    if missing:
        raise FileNotFoundError("plugin mutate ausente: " + ", ".join(missing))

    if is_fully_patched(vendor):
        return "already"

    changed = False
    runner_original = runner.read_text(encoding="utf-8")
    changed = _write_if_changed(runner, runner_original, patch_runner_text(runner_original)) or changed

    mutation_original = mutation_test.read_text(encoding="utf-8")
    changed = (
        _write_if_changed(
            mutation_test, mutation_original, patch_mutation_test_text(mutation_original)
        )
        or changed
    )

    telemetry_original = telemetry.read_text(encoding="utf-8")
    changed = (
        _write_if_changed(telemetry, telemetry_original, patch_telemetry_text(telemetry_original))
        or changed
    )

    if not is_fully_patched(vendor):
        raise ValueError("plugin mutate patch incompleto após replace")
    return "patched" if changed else "already"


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
