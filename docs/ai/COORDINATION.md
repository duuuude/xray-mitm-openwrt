# Current-state and monitor lifecycle contract

This is the normative coordination rule for roadmap drift, local resume
checkpoints and PR CI monitors. It does not replace the independent review and
immutable report/ACK protocol, release qualification, or owner approvals.

## Roadmap baseline is an audit point, not a moving target

`scripts/verify-roadmap-state.sh` refreshes verified GitHub main and requires a
clean, synchronized main checkout. Exactly one baseline must identify an
existing ancestor commit. Every intervening commit is inspected, including
merge parents and side branches; a relevant change followed by a revert still
requires reconciliation.

Only additions/modifications of the regular, non-executable
`docs/ai/MASTER_PLAN.md` file (and empty commits) qualify as bookkeeping.
README, instructions, other docs, tests, scripts, workflows, product files,
unknown paths, deletions, renames and mode/symlink changes are not allowlisted.
A series of qualifying commits returns `READY` without rewriting the baseline.
`READY` means planning-state freshness only, not review or release readiness.

`STALE` means inspect and reconcile relevant changes; `BLOCKED` means resolve
identity, ancestry, cleanliness or concurrent-change uncertainty. Update the
roadmap for meaningful milestones, preferably in the related coherent change,
not in a mandatory plan-only PR after every merge. A directly owner-assigned
repair of this coordination mechanism may proceed on an isolated branch from
verified main after documenting the stale history; it may not claim that the
old plan became ready or waive product/release gates.

## One current checkpoint, separate historical events

### One main chat and one separate operator

Development Lead — Owner Console handles requests, status, implementation and
owner decisions. Only Lead and the authorized operator have permanent private
bindings. Use a registry with `schema_version: 2` and a `roles` object containing
exactly `lead` and `router_validation`, two distinct canonical UUIDs. Keep the
original file digest in Current state. Never commit personal IDs. Verify live
identities independently of titles. For migration retain the original file,
pin and records for existing assignments only. Never downgrade to schema 1
to resolve a routing failure.

Only the registered operator handles authorized device, LuCI and release
validation. “Router & Release Validation” in evidence describes work, never
a chat lookup. No live router access from Lead or temporary agents. Verify the
recipient before handoff even when owner approval is already recorded.

```sh
python3 scripts/coordination-state.py --role-registry /absolute/roles.json \
  --registry-sha256 ORIGINAL_REGISTRY_SHA256 \
  --role router_validation --task-id EXACT_REGISTERED_CHAT_ID
```

If the operator is unavailable, hold that work for the owner. Never substitute
a historical chat or another agent. Release checks alone grant no device access.
Follow the authorized recovery plan. Restore temporary staged files before
stopping and leave restoration unproven without actual evidence.

### Bind an independent reviewer for one PR candidate

Use temporary offline helpers only for useful isolated subtasks. Keep a list of
contributors in the private checkpoint. For each exact PR launch a fresh
independent reviewer alongside CI. Request readiness only, verify the actual
task UUID and exclude Lead, operator, author and all helpers. Check the live
PR and local diff. Run `assign-review` per [HANDOFF.md](HANDOFF.md) and save
the original SHA-256. Before sending substantive work, refresh the PR and
compare the live reviewer UUID and current candidate to that assignment.

```sh
python3 scripts/coordination-state.py --role-registry /absolute/roles.json \
  --registry-sha256 ORIGINAL_REGISTRY_SHA256 \
  --role reviewer --task-id ACTUAL_REVIEWER_UUID \
  --receipt-only \
  --repository duuuude/xray-mitm-openwrt --pr 123 \
  --base FULL_CURRENT_BASE --head FULL_CURRENT_HEAD \
  --diff-sha256 CURRENT_COMPLETE_DIFF_SHA256 \
  --assignment-id ORIGINAL_ASSIGNMENT_ID --assignment-sha256 ORIGINAL_ASSIGNMENT_SHA256
```

Use `--receipt-only` for new assignments and omit it for existing assignments
without the sealed field. `ROUTE_MATCH` establishes local consistency only. Lead must verify actual
identity, independence, current status, original assignment and authority
separately. A changed candidate requires a new review. Any mismatch,
`HOLD_ROUTING` or command error stops dispatch. Never repin to clear a failure.
Check the exact latest turn under AGENTS.md before sending. Inspect a
completed turn and never duplicate or interrupt active work. Keep a single
bounded watch in the main chat for review and CI. Retire the reviewer after
the terminal final and review-v2 receipt are verified. Preserve original
records and protocols for historical or in-flight assignments.

### Resume a task

Keep a secret-free task-scoped checkpoint outside tracked files. Its first
section is **Current state**, with these required fields:

```text
Objective:
Updated at (UTC):
Owner-authorized operations (exact scope; never infer authority):
Repository / worktree / branch:
Expected base / candidate / PR / existing run IDs / review task and report IDs:
Observed identities and evidence timestamps:
Gates: each PROVEN / PENDING / BLOCKED / UNPROVEN, with evidence references:
Active monitor identity and stop condition, or NONE:
Next safe action:
Owner action: exact decision or NONE:
```

Historical events follow in a separate append-only section. They do not
override Current state. Before resuming, read Current state, refresh live
evidence, reconcile any new owner message and update that section. Update after
every material transition and before stopping or switching tasks. Do not copy
old statements such as “no signature exists” into current state after they
cease to be true. A checkpoint is a record, not evidence or an authorization.

Report meaningful progress, results, gaps and any actual owner decision.
Stay quiet on unchanged polls. Never ask the owner to relay
routine reports. Protected merge, signing, publication and router operations
still need their applicable explicit approvals.

## A monitor has one exact assignment and a terminal disposition

Collect fresh GitHub REST PR and existing workflow run records. For a PR CI
monitor, use the read-only `scripts/coordination-state.py` classifier:

```sh
python3 scripts/coordination-state.py --snapshot /absolute/local/snapshot.json \
  --repository duuuude/xray-mitm-openwrt --pr 123 \
  --head FULL_EXPECTED_HEAD --base FULL_EXPECTED_BASE \
  --run-id EXISTING_RUN_ID
```

The snapshot has `observed_at` (timezone-aware ISO timestamp captured at the
start of collection), `pr` (REST pull-request detail record, including `merged`)
and `runs` (list of REST workflow-run detail records). Supply every assigned
run once and no others; multiple `--run-id` arguments are allowed. Collect all
records during that observation, not from cached summaries. Records older than
five minutes, future timestamps, ambiguous identities or malformed evidence
return `HOLD_INVALID` and exit 1. Valid classifications exit 0, including
failure: exit 0 is **not** a success/review/merge gate.

| State | Required coordinator action |
| --- | --- |
| `WAIT` | Keep the existing monitor, quiet while unchanged; keep actual-build-start checkpoint rules. |
| `STOP_CI_TERMINAL` | Stop this CI poller; record results and inspect separate review/ACK gates. |
| `STOP_FAILED` | Stop this assignment; inspect existing failure logs, distinguish proven cause from unknown, report recovery recommendation. Do not rerun automatically. |
| `STOP_MERGED` / `STOP_CLOSED` | Stop the obsolete PR assignment and record its disposition. |
| `STOP_SUPERSEDED` | Stop; reconcile changed head/base before any replacement assignment or review. |
| `HOLD_INVALID` | Pause the monitor, report the evidence conflict and perform a bounded refresh; never keep replaying the old assignment. |

Default to in-chat observation. Schedule only when requested.
For `STOP_*`, the coordinator must pause the corresponding existing
automation using the app's supported automation tool, record that disposition
in Current state and stop polling. For `HOLD_INVALID`, pause before recovery;
do not create a new monitor to recover forgotten state. Use an informative
objective-based name. Repeated identical snapshots produce identical decisions
and do not mutate files, GitHub, schedules or gates. The classifier itself does
not manage app automations; stopping them remains an explicit coordinator step.

The classifier binds repository, PR, head/base, run IDs and PR-event
associations. A run for the wrong head/PR is invalid, never evidence of success.
A merged PR needs `state=closed`, `merged=true`, `merged_at` and a merge SHA;
an open PR's predicted `merge_commit_sha` is not proof of merge. The merged
classification stops polling only; verify actual merged/main state separately
before relying on release provenance. Successful CI always leaves independent
review `UNPROVEN` and protected authority `NONE`. A combined CI/review monitor
must retire only the terminal CI component and continue pending review/ACK
work; stop the whole monitor once all assigned components are terminal.

This change does not alter workflow scheduling, signing tests, the handoff
envelope or the release artifact contract. Those are separately reviewed work.
