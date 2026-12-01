"""Tests for diffkit batch 5: candidate ranking and binary delta runs."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from diffkit.similarity import best_match, similarity_matrix
from diffkit.hexdump import byte_delta_runs


def test_best_match_ranks_candidates():
    cands = ["authentication token refresh",
             "authentication token rotate",
             "database migration helper"]
    hits = best_match("authentication token refresh", cands, n=2)
    assert hits[0]["index"] == 0 and hits[0]["similarity"] == 1.0
    assert hits[1]["index"] == 1
    assert hits[1]["similarity"] > 0.3
    # threshold filters weak matches out
    strict = best_match("zzz", cands, threshold=0.5)
    assert strict == []
    print("test_best_match_ranks_candidates: ok")


def test_similarity_matrix_shape():
    items = ["abcdef", "abcdef", "xyz"]
    m = similarity_matrix(items)
    assert len(m) == 3 and all(len(r) == 3 for r in m)
    assert [m[i][i] for i in range(3)] == [1.0, 1.0, 1.0]
    assert m[0][1] == 1.0 and m[1][0] == 1.0
    assert m[0][2] < 0.2
    print("test_similarity_matrix_shape: ok")


def test_byte_delta_runs_merged_regions():
    old = bytes([0, 1, 2, 3, 4, 5, 6, 7])
    new = bytes([0, 9, 9, 3, 4, 5, 6, 8])
    runs = byte_delta_runs(old, new)
    assert len(runs) == 2
    assert runs[0]["start"] == 1 and runs[0]["length"] == 2
    assert runs[0]["old_hex"] == "0102" and runs[0]["new_hex"] == "0909"
    assert runs[1]["start"] == 7 and runs[1]["length"] == 1
    print("test_byte_delta_runs_merged_regions: ok")


def test_byte_delta_runs_reports_tail():
    old = b"\x01\x02\x03"
    new = b"\x01\x02\x03\x04\x05"
    runs = byte_delta_runs(old, new)
    assert len(runs) == 1
    assert runs[0]["tail"] == "new" and runs[0]["length"] == 2
    print("test_byte_delta_runs_reports_tail: ok")


if __name__ == "__main__":
    test_best_match_ranks_candidates()
    test_similarity_matrix_shape()
    test_byte_delta_runs_merged_regions()
    test_byte_delta_runs_reports_tail()
    print("diffkit batch5 tests passed")
