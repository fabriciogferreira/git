# Card Spec prs.md must surface GitHub CONFLICTING/DIRTY without chat comments.
from olie_card_dump import pr_merge_status_lines


def test_conflicting_is_flagged():
    lines = pr_merge_status_lines(
        {"mergeable": "CONFLICTING", "mergeStateStatus": "DIRTY"}
    )
    assert "- mergeable: `CONFLICTING`" in lines
    assert "- mergeStateStatus: `DIRTY`" in lines
    assert any("merge conflict: yes" in line for line in lines)


def test_clean_has_no_conflict_banner():
    lines = pr_merge_status_lines({"mergeable": "MERGEABLE", "mergeStateStatus": "CLEAN"})
    assert "- mergeable: `MERGEABLE`" in lines
    assert not any("merge conflict: yes" in line for line in lines)


def test_unknown_mergeable_when_missing():
    lines = pr_merge_status_lines({})
    assert "- mergeable: `UNKNOWN`" in lines
    assert not any("merge conflict: yes" in line for line in lines)
