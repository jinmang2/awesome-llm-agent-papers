# Contributing

Contributions that add a relevant, verifiable paper are welcome.

## How to add a paper

Add an entry to the correct section of [`README.md`](README.md), matching the existing format:

```markdown
- **[Full Paper Title](https://arxiv.org/abs/XXXX.XXXXX)** (First-Author Surname et al., Venue Year) - *One-line reason it matters.* [[code](https://github.com/org/repo)]
```

Then open a pull request.

## Requirements

- A working **arXiv or DOI link** is mandatory.
- A **one-line gloss** (in *italics*) is mandatory.
- Add a **`[code]`** link only if an official implementation exists (verify it resolves).
- Put the paper in the section that matches its **role**, following the survey's taxonomy.
- The ⭐ marks the [Starter Kit](README.md#starter-kit); leave it for the maintainer to assign.

## Paper counts

Each section's paper count appears in three places (the Contents index, the section
heading, and the `Show N papers` summary). You don't need to update these by hand —
[`scripts/sync_counts.py`](scripts/sync_counts.py) recounts every section and rewrites them:

```bash
python scripts/sync_counts.py          # fix the counts in place
python scripts/sync_counts.py --check  # verify only (exits non-zero if stale)
```

To have this run automatically on every commit, enable the bundled git hook once:

```bash
git config core.hooksPath .githooks
```

The hook fixes and re-stages `README.md` whenever a commit touches it, so the counts
can never drift. (The `200+` header badge is a deliberate floor and is left untouched.)
