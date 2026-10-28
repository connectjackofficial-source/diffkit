"""Tests for diffkit batch 4: hunk splitting and patch reversal."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from diffkit.lcs import diff_lines
from diffkit.unified import (render_unified, apply_patch, split_hunks,
                             reverse_patch)


def _patch(old, new, name="f.txt"):
    ops = diff_lines(old.splitlines(keepends=True),
                     new.splitlines(keepends=True))
    return render_unified(ops, name, name)


def test_split_hunks_isolates_each_hunk():
    old = "a\nb\nc\nd\ne\nf\ng\nh\n"
    new = "a\nB\nc\nd\ne\nF\ng\nh\n"  # two separate edits
    p = _patch(old, new)
    parts = split_hunks(p)
    assert len(parts) == 2, parts
    # applying only the first hunk fixes exactly one edit
    mid = apply_patch(old, parts[0])
    assert mid == "a\nB\nc\nd\ne\nf\ng\nh\n", mid
    print("test_split_hunks_isolates_each_hunk: ok")


def test_reverse_patch_roundtrip():
    old = "one\ntwo\nthree\n"
    new = "one\nTWO\nthree\nfour\n"
    p = _patch(old, new)
    back = apply_patch(new, reverse_patch(p))
    assert back == old, back
    print("test_reverse_patch_roundtrip: ok")


def test_reverse_of_reverse_is_original():
    old = "x\ny\n"
    new = "x\nz\ny\n"
    p = _patch(old, new)
    from diffkit.unified import parse_unified
    a = parse_unified(p)
    b = parse_unified(reverse_patch(reverse_patch(p)))
    # identical hunk positions and line ops after double reversal
    assert [h["lines"] for h in a["hunks"]] == \
        [h["lines"] for h in b["hunks"]]
    assert [h["old_start"] for h in a["hunks"]] == \
        [h["old_start"] for h in b["hunks"]]
    print("test_reverse_of_reverse_is_original: ok")


if __name__ == "__main__":
    test_split_hunks_isolates_each_hunk()
    test_reverse_patch_roundtrip()
    test_reverse_of_reverse_is_original()
    print("diffkit batch4 tests passed")
