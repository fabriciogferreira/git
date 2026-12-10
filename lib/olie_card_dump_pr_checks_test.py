# Card Spec prs.md must list GitHub Actions results and why a check failed.
from olie_card_dump import failure_excerpt, pr_check_lines, pr_checks_section


def test_passed_check_has_no_reason():
    lines = pr_check_lines(
        [
            {
                "name": "build",
                "workflowName": "Build",
                "status": "COMPLETED",
                "conclusion": "SUCCESS",
                "detailsUrl": "https://github.com/example/repo/actions/runs/1/job/2",
            }
        ],
        reason_for=lambda item: ["não deve aparecer"],
    )
    text = "\n".join(lines)
    assert "### Checks" in lines
    assert "**build**" in text
    assert "conclusion `SUCCESS`" in text
    assert "motivo" not in text


def test_failed_check_includes_reason():
    lines = pr_check_lines(
        [
            {
                "name": "Unit testing",
                "workflowName": "tests",
                "status": "COMPLETED",
                "conclusion": "FAILURE",
                "detailsUrl": "https://github.com/example/repo/actions/runs/1/job/2",
            }
        ],
        reason_for=lambda item: [
            "step: Config project",
            'SQLSTATE[08006] FATAL: password authentication failed for user "root"',
            "Tests: 1116 failed, 1 passed",
        ],
    )
    text = "\n".join(lines)
    assert "**Unit testing**" in text
    assert "workflow `tests`" in text
    assert "conclusion `FAILURE`" in text
    assert "motivo:" in text
    assert "password authentication failed" in text
    assert "1116 failed" in text


def test_empty_checks():
    lines = pr_check_lines([])
    assert "_nenhum check_" in lines


def test_excerpt_keeps_unique_failure_lines():
    log = "\n".join(
        [
            "Unit testing\tConfig project\t2026-12-10T12:38:06.1000000Z   ^[[31;1m⨯^[[39;22m exception model not found",
            "Unit testing\tConfig project\t2026-12-10T12:38:06.2315442Z   ^[[41;1m FAILED ^[[49;22m Tests\\Trait\\EnumerableTest",
            "Unit testing\tConfig project\t2026-12-10T12:38:06.2406423Z   ^[[41;1m FAILED ^[[49;22m Tests\\Trait\\OtherTest",
            'Unit testing\tConfig project\t2026-12-10T12:38:06.2318039Z   ^[[39;1m SQLSTATE[08006] password authentication failed for user "root"^[[39;22m',
            'Unit testing\tConfig project\t2026-12-10T12:38:06.2409136Z   SQLSTATE[08006] password authentication failed for user "root"',
            "Unit testing\tConfig project\t2026-12-10T12:38:06.3184649Z   Tests: 1116 failed, 1 passed",
            "Other job\tStep\t2026-12-10T12:38:06.0000000Z   FAILED should be ignored",
        ]
    )
    excerpt = failure_excerpt(log, "Unit testing")
    assert excerpt.count('SQLSTATE[08006] password authentication failed for user "root"') == 1
    assert any("1116 failed" in line for line in excerpt)
    assert not any("should be ignored" in line for line in excerpt)
    assert not any("exception model not found" in line for line in excerpt)
    assert not any("^[[" in line for line in excerpt)
    assert sum(1 for line in excerpt if line.startswith("FAILED")) == 1
    assert any("linhas FAILED" in line for line in excerpt)


def test_fetch_error_does_not_raise(monkeypatch):
    import olie_card_dump

    def boom(url: str):
        raise RuntimeError("gh offline")

    monkeypatch.setattr(olie_card_dump, "fetch_pr_checks", boom)
    lines = pr_checks_section("enterscience", "LocavApi", "https://github.com/enterscience/LocavApi/pull/218")
    assert any("erro ao buscar os checks: gh offline" in line for line in lines)
