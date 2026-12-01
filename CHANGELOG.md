# Changelog

All notable changes to diffkit.

## 0.6.0 - 2026-11-28

- `patch_stats()` — count added/removed/context lines and files/hunks
  across a multi-file patch, the receipt to check before merging a
  vendor diff

## 0.5.0 - 2026-11-28

- `best_match()` — rank candidate strings by n-gram similarity (near
  duplicate lookup)
- `similarity_matrix()` — symmetric pairwise matrix with 1.0 diagonal
- `byte_delta_runs()` — merged contiguous byte-difference runs with hex
  payloads, plus the resized-buffer tail

## 0.4.0 - 2026-10-28

- `split_hunks()` — break a multi-hunk patch into independent single-hunk
  patches that apply selectively
- `reverse_patch()` — swap file headers, invert +/-, exchange counts, so
  a patch can roll a tree back

## 0.3.0 - 2026-10-18

- `diff_linear` — Hirschberg divide-and-conquer diff: optimal edit
  script with O(N+M) memory for large files (200-case randomized
  optimality suite)
- `diff_lines_ws` — line diff with whitespace normalization, original
  line text preserved in the report

## 0.2.0 - 2026-10-16

- `render_unified` — generate unified patch text from diff ops
  (render/apply round-trip verified by tests)
- CLI subcommands: `diff`, `bytes`, `apply`, `sim`, `tree`, `hex`, `stats`
- `patch_stats` — hunk/added/removed/context tallies from a patch file

## 0.1.0 - 2026-10-16

- `diff_lines` / `diff_bytes` — LCS line diff and byte-block diff
- `parse_unified` / `apply_patch` — unified patch parsing and application
- `ngram_similarity` — character n-gram Jaccard similarity
- `tree_diff` — directory comparison by relative path and sha256
- `hexdump` / `hexdiff` — hex rendering for binary inspection
- Package scaffold: pyproject, MIT license, console script `diffkit`
