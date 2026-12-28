# Changelog

## Unreleased

- Import from [benandez/claude-skills](https://github.com/benandez/claude-skills) at `f386265`. `inventory.sh` and `args.py` now live in `scripts/`, and the workflow ships inside the skill's folder instead of being copied to `~/.claude/workflows/`. `SKILL.md` uses the new paths.
- `SKILL.md` names `args.py`, not the workflow, as the home of the packing rules.
- Red CI at the reviewed commit becomes a confirmed P1 in the workflow's result. `args.py` takes the CI result as a new, required argument.
- The verdict is Incomplete, not Ship, when a reviewer, the hotspot planner or a verifier fails, and `failedReviewers` lists which.
- Findings are merged only when an agent judges them the same defect, not because they are within ten lines of each other.
- `inventory.sh` compares counts as numbers, so macOS's padded `wc` output no longer marks clean PRs as drifting.
- Add package, planner and inventory tests and scoped CI.
