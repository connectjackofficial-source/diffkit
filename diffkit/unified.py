"""Unified diff parsing and patch application.

Implements the classic unified diff format:
    --- old
    +++ new
    @@ -l,s +l,s @@ context
with no dependency on difflib's patch machinery — we hand-roll the
hunk parser and the line-number arithmetic.
"""
from __future__ import annotations

_HUNK_RE = r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@"


class PatchApplyError(ValueError):
    """Raised when a patch cannot be applied in strict mode."""


def parse_unified(text: str) -> dict:
    """Parse a unified diff string.

    Returns {"old": name, "new": name, "hunks": [
      {"old_start": int, "old_count": int, "new_start": int,
       "new_count": int, "lines": [(op, line), ...]}]} where op is
    one of " ", "+", "-" (and "\\" no-newline markers are skipped).
    """
    lines = text.splitlines()
    old_name = new_name = None
    hunks = []
    cur = None
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("--- ") and old_name is None:
            old_name = ln[4:].lstrip()
        elif ln.startswith("+++ ") and new_name is None:
            new_name = ln[4:].lstrip()
        elif ln.startswith("@@"):
            import re
            m = re.match(_HUNK_RE, ln)
            if not m:
                i += 1
                continue
            old_s, old_c, new_s, new_c = (int(g or 1) for g in m.groups())
            cur = {"old_start": old_s, "old_count": old_c,
                   "new_start": new_s, "new_count": new_c, "lines": []}
            hunks.append(cur)
        elif cur is not None and ln[:1] in (" ", "+", "-"):
            cur["lines"].append((ln[:1], ln[1:]))
        elif cur is not None and ln[:1] == "\\":
            pass  # "\ No newline at end of file"
        i += 1
    return {"old": old_name, "new": new_name, "hunks": hunks}


def render_unified(ops, old_name: str = "a", new_name: str = "b",
                   context: int = 3) -> str:
    """Render diff ops (from :func:`diffkit.lcs.diff_lines`) as unified text.

    Groups change runs with surrounding context lines into hunks; a
    pure insertion at the top of the file becomes ``@@ -0,0 +1,k @@``.
    """
    seq = []
    old_no = new_no = 0
    for op in ops:
        if op["op"] == "eq":
            old_no += 1
            new_no += 1
            seq.append((" ", op["line"], old_no, new_no))
        elif op["op"] == "del":
            old_no += 1
            seq.append(("-", op["line"], old_no, None))
        else:
            new_no += 1
            seq.append(("+", op["line"], None, new_no))

    out = [f"--- {old_name}", f"+++ {new_name}"]
    i, n = 0, len(seq)
    while i < n:
        if seq[i][0] not in ("+", "-"):
            i += 1
            continue
        j = i
        while j < n and seq[j][0] in ("+", "-"):
            j += 1
        s = max(0, i - context)
        e = min(n, j + context)
        win = seq[s:e]
        old_start = next((x[2] for x in win if x[2] is not None), 0)
        new_start = next((x[3] for x in win if x[3] is not None), 1)
        old_count = sum(1 for x in win if x[0] in (" ", "-"))
        new_count = sum(1 for x in win if x[0] in (" ", "+"))
        out.append(f"@@ -{old_start},{old_count} +{new_start},{new_count} @@")
        for op, line, _, _ in win:
            out.append(f"{op}{line}")
        i = e
    return "\n".join(out) + "\n"


def apply_patch(old_text: str, patch_text: str, strict: bool = False) -> str:
    """Apply a unified patch to text and return the patched text.

    Positions are 1-based; a hunk with old_start == 0 means a pure
    insertion at the top of the file.

    With ``strict=True``, a context line that does not match the file
    raises :class:`PatchApplyError`; in lenient mode (default) the
    patch is applied positionally regardless.
    """
    parsed = parse_unified(patch_text)
    lines = old_text.splitlines(keepends=True)
    for hunk in parsed["hunks"]:
        read = max(hunk["old_start"] - 1, 0)  # 0-based read position
        out = []
        for op, ln in hunk["lines"]:
            if op == " ":
                if read < len(lines) and lines[read].rstrip("\n") == ln:
                    out.append(lines[read])
                    read += 1
                elif strict:
                    raise PatchApplyError(
                        f"context mismatch at hunk {hunk['old_start']}: "
                        f"expected {ln!r}, got "
                        f"{lines[read].rstrip(chr(10))!r}"
                        if read < len(lines) else
                        f"context mismatch: file ended, expected {ln!r}")
                else:
                    out.append(ln + "\n")
            elif op == "-":
                if strict:
                    if read < len(lines) and lines[read].rstrip("\n") == ln:
                        read += 1
                    else:
                        raise PatchApplyError(
                            f"deleted line mismatch at hunk "
                            f"{hunk['old_start']}: expected {ln!r}, got "
                            f"{lines[read].rstrip(chr(10))!r}"
                            if read < len(lines) else
                            f"deleted line mismatch: file ended, "
                            f"expected {ln!r}")
                else:
                    read += 1
            else:  # "+"
                out.append(ln + "\n")
        prefix = lines[: hunk["old_start"] - 1] if hunk["old_start"] > 1 else []
        lines = prefix + out + lines[read:]
    return "".join(lines)


def split_hunks(patch_text: str) -> list:
    """Split a unified patch into independent single-hunk patches.

    Each returned element is a full renderable patch (header + one
    hunk), so a caller can apply hunks selectively — e.g. skip the
    risky part of a diff, keep the safe part.
    """
    parsed = parse_unified(patch_text)
    out = []
    for hunk in parsed["hunks"]:
        head = f"--- {parsed['old'] or 'a'}\n+++ {parsed['new'] or 'b'}\n"
        lines = [f"@@ -{hunk['old_start']},{hunk['old_count']} "
                 f"+{hunk['new_start']},{hunk['new_count']} @@"]
        for op, ln in hunk["lines"]:
            lines.append(f"{op}{ln}")
        out.append(head + "\n".join(lines) + "\n")
    return out


def reverse_patch(patch_text: str) -> str:
    """Reverse a unified patch (undo an applied change).

    Swaps the old/new headers and inverts every hunk's +/- lines and
    line counts, so ``apply_patch(reverse_patch(p), p)`` round-trips.
    """
    parsed = parse_unified(patch_text)
    out = [f"--- {parsed['new'] or 'a'}", f"+++ {parsed['old'] or 'b'}"]
    for hunk in parsed["hunks"]:
        new_lines = []
        for op, ln in hunk["lines"]:
            if op == " ":
                new_lines.append((" ", ln))
            else:
                new_lines.append(("-" if op == "+" else "+", ln))
        # swap counts: old_count <-> new_count
        out.append(f"@@ -{hunk['new_start']},{hunk['new_count']} "
                   f"+{hunk['old_start']},{hunk['old_count']} @@")
        for op, ln in new_lines:
            out.append(f"{op}{ln}")
    return "\n".join(out) + "\n"


def patch_stats(patch_text: str) -> dict:
    """Count added/removed/context lines in a multi-file patch.

    Returns {"files", "hunks", "added", "removed", "context"} — the
    receipt you want before merging a big vendor patch: how many lines
    of which kind, minus the noise of headers.

    Parses every "--- " header, not just the first line, so a
    concatenated multi-file diff reports all its files.
    """
    stats = {"files": 0, "hunks": 0, "added": 0, "removed": 0,
             "context": 0}
    in_patch = False
    for ln in patch_text.splitlines():
        if ln.startswith("--- "):
            stats["files"] += 1
            in_patch = True
            continue
        if ln.startswith("+++ ") or not in_patch:
            continue
        if ln.startswith("@@"):
            stats["hunks"] += 1
        elif ln.startswith("+"):
            stats["added"] += 1
        elif ln.startswith("-"):
            stats["removed"] += 1
        elif ln.startswith(" "):
            stats["context"] += 1
    return stats
