# Reporting Findings

Every finding uses the same shape, whether it appears in a text report, a structured findings tool or a comment on a pull request. Readers learn the shape once and can triage at a glance.

## Severity tags

Severity is a priority rank from `[P1]` (most severe) to `[P5]` (least severe), always followed by its name. Rate impact times likelihood, not how interesting the finding is. Each finding starts with exactly one label.

| Label | Meaning | Examples |
|---|---|---|
| `[P1] CRITICAL` | Will cause serious harm in normal use, or is exploitable to cause serious harm. Block the merge. An exploit with limited impact is ranked by that impact, not raised to P1 because it is exploitable. | Auth bypass, SQL injection, data loss or corruption, crash on the main path, irreversible migration bug |
| `[P2] MAJOR` | Wrong behaviour that users or operators will hit, or a serious risk under realistic conditions. Fix before merging. | Race causing duplicate charges, unhandled error on a common path, breaking API change, N+1 on a hot endpoint |
| `[P3] MINOR (Defect)` | Wrong behaviour in edge cases or uncommon conditions, with limited impact. Fix in this change; need not block the merge. | Missing timeout, edge-case off-by-one, error swallowed on a rare path |
| `[P4] MINOR (Quality)` | No wrong behaviour today, but a real maintainability or operability cost, or a clear improvement with small impact. Fix when convenient. | Missing test for new logic that works, wrong-altitude fix, misleading log message, small duplication, avoidable complexity |
| `[P5] NIT` | Style or taste; no behavioural effect. In a report a person reads, count rather than list them unless there are no real defects or the user asked for a thorough pass. When a host sets the output, report them if its severity threshold reaches `[P5]` or it sets none. When you post to a pull request yourself, unattended and with no threshold configured, leave them out (`references/verification.md`). | Formatting the linter missed, naming, wording |

`[P1]` and `[P2]` block the merge; `[P3]` to `[P5]` do not.

A change that fails a gate the project enforces cannot merge as it stands, so the finding is at least `[P2] MAJOR` however small the real risk. A gate counts as enforced when it is a required check, or when it is an analyser's quality gate (such as SonarQube's) that the project shows it keeps passing. The evidence is in its docs (`AGENTS.md`, `CONTRIBUTING.md` or the like say so), or in its recent history (commits that fix the analyser's alerts before merging). An advisory analyser that meets none of these is ranked by real risk like any other finding. The `[P2]` floor holds before the gate has run, when the new code plainly breaks a rule the gate enforces. Word the claim as the gate failing, not as an exploit ("`--deb` and `--output` trip `pythonsecurity:S8707`, which the SonarQube quality gate enforces"). A verifier can then refute it only by showing that the rule doesn't fire or that the gate isn't enforced. In the body, rate the real risk on its own ("the real risk is low because only the release job passes these paths"). The rule below, to pick the less severe of two labels, does not lower it: the gate, not the reviewer, decides that it blocks. A false alarm from the analyser is still `[P2]`, with the fix being to suppress it the way the project records suppressions, since it blocks until someone does.

A required build that cannot compile, on any platform, target or configuration the project ships, is at least `[P1] CRITICAL`: nothing ships from it. This holds when the leg that builds it was skipped or did not run, and the defect was found by reading (`axes/cross-platform.md`, "Platform-gated code and skipped CI legs"). A skipped leg is never a reason to rank it lower or to file it as a process note.

`(Defect)` versus `(Quality)` depends on whether the code behaves wrongly, not on what kind of work the fix is. A missing test is `[P4] MINOR (Quality)` on its own; if the untested code is actually broken, report the bug at its own rank and mention the missing test in the fix.

Documentation behaves wrongly when someone acts on it. A false claim that an operator, user or integrator will follow (a recovery step that doesn't recover, a wrong error code to search for, a compatibility promise the format breaks) is a `(Defect)`, ranked by what following it causes, on the same scale as code: `[P3]` usually, `[P2]` when following it leaves them stuck in normal use, and `[P1]` when following it in normal use loses or corrupts data (a recovery step that deletes the only copy). Stale or imprecise wording that changes no one's action is `[P4] MINOR (Quality)`.

When torn between two labels, pick the less severe one (the higher number) and say what would raise it ("[P3] MINOR (Defect), or [P2] MAJOR if this endpoint is public").

Confidence is separate from severity. A finding is **Confirmed** (traced end to end or reproduced) or **Plausible** (credible path, but the deciding fact is out of reach, such as production config, another service or a runtime condition you can't reproduce). State it only when Plausible, together with what would confirm it. If you could check that yourself (read a file, search, run a test), do it before reporting: the finding is then Confirmed or dropped. A Plausible `[P1] CRITICAL` still belongs at the top. `references/verification.md` has the full rules.

The label is meant to be machine-readable. It is always one of exactly these five strings, spelled and cased as shown, and always the first thing on the finding's line, with no list marker, heading or other text before it (this includes the one-line items under **Also noted**):

- `[P1] CRITICAL`
- `[P2] MAJOR`
- `[P3] MINOR (Defect)`
- `[P4] MINOR (Quality)`
- `[P5] NIT`

The `[Pn]` rank is the primary key: automation can sort and gate on `^\[P[1-5]\]` alone, and the name after it must always match the rank (never `[P2] MINOR (Defect)`). Don't use other severity words (high, low, blocker, medium) instead of these labels.

## Classifying a finding

Classify every finding along six attributes, each judged on its own. The `[Pn]` label is the overall priority that comes out of them.

| Attribute | Question | Values |
|---|---|---|
| Severity | How serious is the consequence if it happens? | The consequence in a few words: data loss, cross-tenant read, a wrong total, a misleading log line |
| Likelihood | How likely is it to happen? | `high` (normal use hits it), `medium` (realistic but uncommon conditions), `low` (rare conditions or a determined attacker with unusual access) |
| Confidence | How strong is the evidence? | `Confirmed` or `Plausible` (`verification.md`) |
| Blast radius | How much of the system does it affect? | `local` (one call or record), `feature` (one feature or user), `service` (one service or every user of it), `system` (several services, every tenant, or stored data at large) |
| Actionability | Is there a practical fix? | `fix` (a concrete change, given), `decision` (needs someone to choose, named), `accept` (no practical fix; track the risk) |
| Attribution | Is it the change's doing? | `introduced` (the change adds it), `worsened` (it existed, and the change makes it worse or more likely), `exposed` (it existed but was unreachable or harmless, and the change makes it reachable or depends on it), `pre-existing` (it was there before and the change doesn't touch it; you found it while reviewing) |

Set the `[Pn]` label from severity, then move it by likelihood and blast radius: a severe consequence that is unlikely and local can rank lower, and a moderate one that hits every tenant in normal use can rank higher. Use the table above for the labels, and the gate rule above for the gate floor. Confidence never raises or lowers the label; it is stated separately.

Attribution decides what the finding means for this change:
- `introduced`, `worsened` and `exposed` findings belong to the change. They count towards the verdict, and the `[P1]`/`[P2]` ones block the merge.
- `pre-existing` findings never block the merge and never change the verdict. Report them with the `(pre-existing)` marker, in their own section of the report, at their own severity, so they can be fixed apart from this change. A pre-existing defect that the change's code path now relies on is `exposed`, not `pre-existing`.

Write the classification on the line under the location, in this order: `**Classification:** <severity consequence> · likelihood <value> · <Confirmed|Plausible> · blast radius <value> · <fix|decision|accept> · <attribution>`. Where a host's format has fields for some of these, fill those fields and keep the rest on the line.

## The comment format

Use this for every finding, in reports and on PRs alike:

```markdown
[P2] MAJOR <one-line claim: the defect, not the topic>
`path/to/file.py:42`
**Classification:** <consequence> · likelihood <high|medium|low> · <Confirmed|Plausible> · blast radius <local|feature|service|system> · <fix|decision|accept> · <introduced|worsened|exposed|pre-existing>

**Issue:** <what is wrong, in 1-3 sentences, pointing at the code.>

**Why it matters:** <how it fails: concrete input or state → wrong outcome, and who is affected. Cite the lines outside the hunk that the scenario depends on (the definition, the caller, the missing guard).>
<If Plausible: "Plausible: confirmed if <a check you could not make from here>.">

**Suggested fix:** <the specific change; a short snippet if clearer than prose.>
```

- **The label is the first thing in the comment**, exactly one of the five labels above (rank and name), followed by the claim on the same line.
- **Issue, then why, then fix**, always in that order, so the author understands the problem before reading the remedy.
- **Suggest a fix whenever you can.** Keep it minimal and in the codebase's style. If several fixes are reasonable, give the one you'd pick and name the trade-off in a sentence. If you can't propose one, replace the fix section with **Next step:** saying what to check or decide, or ask a question.
- **One defect per comment.** If the same bug appears in five places, make one finding that lists the locations (on a PR, comment on the first and list the rest).
- **Attribution markers.** A `worsened`, `exposed` or `pre-existing` finding adds its attribution in brackets after the full label, for example `[P3] MINOR (Defect) (exposed) …` or `[P2] MAJOR (pre-existing) …`. An `introduced` finding has no marker. `pre-existing` findings go in the report's own section and never block the merge ("Classifying a finding").
- **Self-checked findings** posted past the unattended verifier-run budget (`references/verification.md`) add `(self-checked)` after the full label the same way, for example `[P4] MINOR (Quality) (self-checked) …`. Where a host's format keeps the label in a separate field, follow that format and put `(self-checked)` wherever it allows: at the start of the title, or else at the start of the body. Never drop the marker.
- **Questions are fine** when a finding hinges on something you can't see: `[P2] MAJOR Can user_id be null here?` followed by what breaks if it can.

Example:

````markdown
[P2] MAJOR Refund amount can go negative when a partial refund exceeds the remaining balance
`billing/refunds.py:88`
**Classification:** money paid out beyond the charge · likelihood medium · Confirmed · blast radius feature · fix · introduced

**Issue:** `issue_refund` subtracts `amount` from `order.balance` without checking it against the remaining balance.

**Why it matters:** two partial refunds of 60 on a 100 order both pass validation (`RefundRequest.validate` at `billing/schemas.py:31` only checks `amount > 0`), leaving a balance of -20 and paying out 20 more than was charged.

**Suggested fix:** reject refunds larger than the remaining balance inside the same transaction:

```python
if amount > order.balance:
    raise RefundExceedsBalance(order.id, amount, order.balance)
```
````

## Change-set integrity and publication guard

Before giving an unqualified merge verdict, reconcile the diff file list with the provider's reported changed-file count and account for any missing/truncated, binary, submodule or LFS content. State the coverage: files fully reviewed, skimmed and unavailable. If material cannot be retrieved, set the verdict to **Incomplete review**, list the missing material, and do not claim the PR is safe to merge. This verdict takes precedence over any otherwise-positive merge assessment.

For PR publication, preserve `reviewed_head_sha`, `reviewed_base_sha` and **`reviewed_merge_base_sha`** (the actual comparison commit used to produce the reviewed diff). **Immediately before POST**, run:

```bash
python <skill-dir>/scripts/check_pr_revision.py --repo <owner/repo> --pr <n> \
  --reviewed-head <head-sha> --reviewed-base <base-sha> --reviewed-merge-base <merge-base-sha>
```

The helper requires an unchanged head. If only the base tip advanced, it queries GitHub's compare API for `merge_base_commit.sha` and accepts the review **only if the merge-base remains identical**; it rechecks the PR refs to detect a base move during that query. A changed merge-base, absent response, inaccessible fork commit or timed-out query stops publication. An unrelated base advance with the *same* merge-base leaves the reviewed diff intact, but new base code can still affect integration compatibility. For high-stakes reviews whose conclusions depend on base-branch context, add `--strict-base` to reject **any** base-tip movement. On failure, re-review the affected revision, regenerate line anchors and reverify findings. Use `reviewed_head_sha` as `commit_id`, never the latest SHA. A preflight check cannot eliminate the race after it; enforce revision matching in the host's posting queue when possible and report staleness if the server rejects an anchor.

## CI legs that did not run

A CI leg that was skipped, cancelled or never started at the pinned head is not a pass. Name each one in the verdict, with what it builds or tests and what in the change that leaves unverified. A verdict that depends on such a leg is conditional on it ("Merge after fixes. The Windows build did not run; `src/platform/windows.rs` was checked by reading only."). Code that only that leg builds is checked by reading, and a defect found that way is a finding at its own rank.

## Step ledger

Every report carries a step ledger: one line per workflow step in `SKILL.md`, in this order, each marked `done`, `skipped` with the reason, or `n/a` with why the step had nothing to do. Where a step couldn't be done as written, mark it done, say what you did instead and what that leaves unverified.

| Step | Done means |
|---|---|
| Pin | head, base and merge-base recorded (or the local diff fixed) |
| Feedback | top-level comments, review summaries and inline threads read, and each defect they report verified at the pinned head |
| Checks | every check and analyser alert read at the pinned head, and every leg that did not run named |
| Intent | the description, commits, closed issues and cited requirements read, clause by clause |
| Completeness | the diff reconciled with the provider's file count |
| Axes and references | the core checklist, language files and axes loaded in full, and named; a file read only in part is named with the part read |
| Context | surrounding code, definitions, callers, rules (with `project-rules.md`) and history read; upgraded dependencies compared between pins; code only a skipped leg builds read |
| Angles | every evaluation axis covered, and the sweep repeated until it added nothing |
| Verification | `verification.md` read, and every reported finding verified at the selected depth |

Record the feedback counts too: how many items were read from each source, how many reported defects were verified, and how many of those are still present.

A step that was skipped and not listed makes the report false. Steps 1–3 of `SKILL.md` (pin through context) are what every finding and every "no issues" rests on, so a review that skipped any of them cannot get an unqualified verdict: use **Incomplete review**, or make the verdict conditional on the skipped step. For a local change with no pull request, Feedback and Checks are `n/a`.

## Skill gaps

End the report with a short **Skill gaps** list: each check you had to invent because no loaded file covered the change, and each instruction that didn't fit it (a command this host can't run, a step with nothing to act on), one line each with what you did instead. Its reader is the skill's owner, who folds it back into the skill. Write "None" when there were none. A gap never lowers the verdict's bar: if the deciding check isn't in the skill and wasn't done, the verdict says so.

## Text report template

```markdown
## Review: <short description of the change>

**Verdict:** <Ready to merge | Merge after fixes | Needs rework | Incomplete review>, judged on the change's own findings (introduced, worsened or exposed), never on pre-existing ones. <One sentence on the most important issue, why it's clean, or which material was unavailable. Use Incomplete review when change-set coverage cannot be established. Say Ready to merge only when every gating check has passed. While one fails, the verdict is not Ready to merge. While one is still running, name it and its state and make the verdict conditional on it ("Ready to merge once SonarQube passes; it is still running"), never a bare Ready to merge. Name every CI leg that was skipped, cancelled or did not run at the pinned head, and what it leaves unverified. A review that skipped any of steps 1–3 gets Incomplete review or a verdict conditional on the skipped step.>

**Scope:** <what was reviewed, e.g. "PR #123 (feature/x → main), 14 files, +420/-85">. Languages: <list>. Axes: <axes loaded, or "none">. PR snapshots: <reviewed_head_sha>, <reviewed_base_sha>, <reviewed_merge_base_sha>.

**Coverage:** <N fully inspected, N skimmed, N unavailable; any truncated or binary files and known gaps>.

**Verification:** <mode and safe checks run>; <"N findings checked by fresh verifiers; M refuted and dropped." | "N findings checked by fresh verifiers; M refuted and dropped; K self-checked only, past the verifier-run budget." | "Not independently verified: <reason, e.g. no subagents available>.">

**Feedback:** <N items read: C top-level comments, R review summaries, T inline threads; M reported defects verified, K still present (reported as findings, citing each report) | n/a: no pull request>.

**Steps:**
- Pin: <done | skipped: reason | n/a: reason; anything done instead, and what it leaves unverified>
- Feedback: <…>
- Checks: <…; legs that did not run>
- Intent: <…>
- Completeness: <…>
- Axes and references: <…; the files loaded>
- Context: <…>
- Angles: <…>
- Verification: <…>

### Findings

<Each finding in the comment format above, most severe first, separated by a blank line or `---`.>

### Also noted

[P3] MINOR (Defect) <item held back by the display limit: claim and `file:line` on one line>

[P4] MINOR (Quality) <another held-back item; one per line, most severe first, each starting with its own full label, blank line between them>

<N [P5] NIT findings omitted>

### Pre-existing, not caused by this change

<Defects found while reviewing that the change neither introduced, worsened nor exposed, in the comment format with the `(pre-existing)` marker. They don't affect the verdict. Omit the section when there are none.>

### Not covered
- <Files skimmed or skipped, checks you couldn't run, assumptions made>
- <Evaluation axes the change gave nothing to check, and any dimension (depth, breadth, time, conditions) where the investigation stopped short of what the change's risk called for>

### Skill gaps
- <A check you invented because no loaded file covered it, or an instruction that didn't fit this change, and what you did instead; "None" if there were none>
```

## Posting comments on a pull request

Post only when requested by the user or enabled in an explicitly authorized review bot. Submit everything as **one review**, so the author gets a single notification and the comments arrive together:

1. Use the **pinned review snapshot**, not an updated HEAD: record head, base tip, and comparison merge-base. A bare PR number can resolve against the wrong repository; pass `--repo` explicitly.
2. Write the review to a JSON file (comment bodies contain backticks and newlines, so don't pass them on the command line):

   ```json
   {
     "commit_id": "<reviewed_head_sha>",
     "event": "COMMENT",
     "body": "<verdict line, scope, and any findings that can't be anchored to a diff line>",
     "comments": [
       {"path": "billing/refunds.py", "line": 88, "side": "RIGHT", "body": "[P2] MAJOR Refund amount can go negative …"},
       {"path": "billing/refunds.py", "start_line": 90, "line": 94, "side": "RIGHT", "body": "[P3] MINOR (Defect) …"}
     ]
   }
   ```

3. **Immediately before POST**, run the revision guard described above using the recorded head, base, and merge-base. Require an unchanged reviewed head and comparison basis (or unchanged base tip in `--strict-base` mode). Abort and re-review if it fails. Do not edit the payload or perform additional file inspection between this check and publishing.
4. Submit it: `gh api repos/<owner>/<repo>/pulls/<n>/reviews --method POST --input review.json`.

- `line` must be on a line in the PR's diff (`RIGHT` for the new version, `LEFT` for deleted lines). A finding about code outside the diff goes in the review `body` in the same tag-first format.
- Use `"event": "COMMENT"` unless the user asks you to approve or request changes.
- When the fix replaces exactly the commented lines, put it in a GitHub suggestion block so the author can apply it with one click:

  ````markdown
  **Suggested fix:**
  ```suggestion
  if amount > order.balance:
      raise RefundExceedsBalance(order.id, amount, order.balance)
  ```
  ````

## When the change is clean

Say so plainly: "No defects found." Then list what you checked, so the reader knows that "clean" reflects coverage and not a skim. Don't invent findings to look thorough.
