"""Classic hexdump rendering for binary inspection."""
from __future__ import annotations


def hexdump(data: bytes, width: int = 16, offset: int = 0) -> str:
    """Render bytes as an offset + hex + ASCII table.

    >>> print(hexdump(b"hello\\x00\\xffworld"))
    00000000  68 65 6c 6c 6f 00 ff 77 6f 72 6c 64              |hello..world|
    """
    out = []
    for i in range(0, len(data), width):
        chunk = data[i:i + width]
        hex_part = " ".join(f"{b:02x}" for b in chunk)
        hex_part = hex_part.ljust(width * 3 - 1)
        ascii_part = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        out.append(f"{offset + i:08x}  {hex_part}  |{ascii_part}|")
    return "\n".join(out)


def hexdiff(old: bytes, new: bytes, width: int = 16) -> str:
    """Hexdump both buffers side by side for visual comparison."""
    a = hexdump(old, width).splitlines()
    b = hexdump(new, width).splitlines()
    n = max(len(a), len(b))
    out = []
    for i in range(n):
        la = a[i] if i < len(a) else ""
        lb = b[i] if i < len(b) else ""
        out.append(f"{la:<60}  |  {lb}")
    return "\n".join(out)


def byte_delta_runs(old: bytes, new: bytes) -> list:
    """Contiguous runs of differing bytes between two buffers.

    Returns [{"start", "length", "old_hex", "new_hex"}] where a run is
    merged when differing offsets are adjacent. This is the binary-patch
    triage view: which regions changed, and how much of each.

    Insertions shift everything after them, so for resized buffers only
    the common prefix is compared — callers patching fixed-offset
    structures (headers, records) are the intended users.
    """
    n = min(len(old), len(new))
    runs = []
    start = None
    for i in range(n):
        if old[i] != new[i]:
            if start is None:
                start = i
        elif start is not None:
            runs.append({"start": start, "length": i - start,
                         "old_hex": old[start:i].hex(),
                         "new_hex": new[start:i].hex()})
            start = None
    if start is not None:
        runs.append({"start": start, "length": n - start,
                     "old_hex": old[start:n].hex(),
                     "new_hex": new[start:n].hex()})
    if len(old) != len(new):
        longer = "new" if len(new) > len(old) else "old"
        tail_start = n
        tail_len = abs(len(new) - len(old))
        tail = (new if longer == "new" else old)[tail_start:]
        runs.append({"start": tail_start, "length": tail_len,
                     "old_hex": old[tail_start:] if longer == "old" else "",
                     "new_hex": new[tail_start:] if longer == "new" else "",
                     "tail": longer})
    return runs
