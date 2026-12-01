"""diffkit batch 6: patch statistics."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from diffkit.unified import patch_stats

ONE = """--- a.txt
+++ b.txt
@@ -1,3 +1,4 @@
 keep
-old
+new
+extra
 keep2
"""

TWO = """--- a.txt
+++ b.txt
@@ -1,2 +1,2 @@
-a
+b

--- c.txt
+++ c.txt
@@ -5,2 +5,3 @@
 ctx
+x
+y
"""


def test_patch_stats_single_file():
    s = patch_stats(ONE)
    assert s == {"files": 1, "hunks": 1, "added": 2, "removed": 1,
                 "context": 2}
    print("test_patch_stats_single_file: ok")


def test_patch_stats_multi_file():
    s = patch_stats(TWO)
    assert s["files"] == 2
    assert s["hunks"] == 2
    assert s["added"] == 3 and s["removed"] == 1
    assert s["context"] == 1
    print("test_patch_stats_multi_file: ok")


def test_patch_stats_empty():
    assert patch_stats("") == {"files": 0, "hunks": 0, "added": 0,
                              "removed": 0, "context": 0}
    print("test_patch_stats_empty: ok")


if __name__ == "__main__":
    test_patch_stats_single_file()
    test_patch_stats_multi_file()
    test_patch_stats_empty()
    print("diffkit batch6 tests passed")
