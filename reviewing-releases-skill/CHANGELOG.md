# Changelog

## Unreleased

- Import from [benandez/claude-skills](https://github.com/benandez/claude-skills) at `f386265`. The scripts and workflow are unchanged, but `inventory.sh` and `args.py` now live in `scripts/`, and the workflow ships inside the skill's folder instead of being copied to `~/.claude/workflows/`. `SKILL.md` uses the new paths.
- `SKILL.md` names `args.py`, not the workflow, as the home of the packing rules.
- Add package, planner and inventory tests and scoped CI.
