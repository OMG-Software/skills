# Changelog

## Unreleased

- Import from [benandez/claude-skills](https://github.com/benandez/claude-skills) at `f386265`. `scan.py` now lives in `scripts/`, and `SKILL.md` calls it there.
- `scan.py` carries an approval only when the approved change, replayed on the head's base, gives exactly the head's code. Reordered or moved edits, a conflict in code, and a failed Git command no longer carry it. Needs Git 2.40+.
- `scan.py` applies every exclusion (blocked author, size, CI, threads and the rest) to a PR with a small change since approval, not only to the other candidates.
- `scan.py` checks one commit throughout: it flags a PR whose head or reviews change during the scan, or whose fetched commit isn't the head it assessed, or that has more reviews, labels, threads or checks than it reads.
- `scan.py` treats a root `README.md` or `CHANGELOG.md` as docs when carrying an approval, and no longer stops on a thread from a deleted account.
- `SKILL.md` uses the refs `scan.py` creates (`refs/scan/pr-N`) and checks for the merge queue with an endpoint that lists rules.
- Add package and `scan.py` tests and scoped CI.
