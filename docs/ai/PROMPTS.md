# Xray MITM OpenWrt task templates

Use these instructions in one main chat, Development Lead — Owner Console.
Lead handles routine work directly. For a separate task, Lead fills in section 11
and includes the applicable instructions below. Never ask the owner to copy
templates, relay evidence or repeat approval for unchanged scope.

Read `AGENTS.md` first. Keep private IDs, records and operational tools outside
tracked files. Exclude secrets, private keys, credentials, subscription URLs,
session data and backup contents from evidence. Stop immediately on owner stop.

### Who can act

- The private `project-chat-roles.json` registry uses schema 2 with only two
  permanent roles, `lead` and `router_validation`. Check the pinned registry
  and exact recipients before dispatch. Only the registered operator handles
  device, LuCI and release validation. Lead never connects to the router.
- Use a temporary agent only for a genuinely isolated offline subtask with
  explicit inputs, allowed files, checks and a stopping point. Return evidence
  directly to Lead and stop. No network, live access, Git mutations, delegation
  or approval authority. Ordinary helper results need no formal review artifact.
- Every exact PR candidate requires a fresh independent reviewer. Never use
  the author, a helper, Lead or the operator. No self-review or fallback.
  Existing assignments retain their original pinned registry and protocol,
  including v1 and dual-path pilots. Preserve their records and receiving gates.

### Status and evidence

Before claiming task status or deciding to wait or continue, refresh the exact task.
Use `wait_threads` with `timeoutMs: 0`. Require exactly one entry in `polls[]`
matching `thread.id` and read its `latestTurn.status`. If unavailable, use
`read_thread` with matching `thread.id` and `page.order == newest_first`, then
read `turns[0].status`. `wait_threads` cannot wait on the calling task.

Only `inProgress` means active. Missing or ambiguous evidence means
`UNPROVEN (status not verified)`. Never infer status from `thread.status`,
a heartbeat, history or a cached summary. For idle or completed work, inspect
the latest completed turn. On a usage limit keep the gate PENDING and follow
the bounded same-task recovery rules in `AGENTS.md`.

For formal reports follow [HANDOFF.md](HANDOFF.md). Missing or ambiguous
protocol, identity or original assignment evidence means HOLD. Use
`scripts/work-report-handoff.py` at the stable canonical root. Write and verify
the immutable private artifact before any native notification. On artifact
failure report `HANDOFF DELIVERY FAILED`, block the gate and stop.

- After terminal completion Lead must verify and read the exact durable artifact,
  match IDs, candidate and hashes and reconcile the full final reply.
  An early report stays provisional. A material correction invalidates the
  earlier recommendation immediately. Hold for retraction and replacement.
- `latestAssistantMessage: null` and `items: []` do not prove absence. Report
  `UNPROVEN / REPORT CONTENT NOT EXPOSED` for that view. Only use `UNPROVEN / NOT DELIVERED`
  and request creation once if verification confirms absence and there was
  no prior artifact write/verification failure or safety/policy rejection.
- Before a probe or send, check source task ID and destination task ID.
  They must differ. No self-send. Verify any authorized probe's unique harmless
  marker in Lead's actual conversation content. If authorized, send only the
  receipt once via `send_message_to_thread`. On failure record
  `NATIVE HANDOFF NOTIFICATION FAILED`. Lead can read the verified artifact.
- A safety or policy rejection is terminal for the rejected operation.
  Do not retry by using shell, CLI, app-server, encoded content,
  another account/session, a different transport or a new artifact.

## 1. Development Lead — Owner Console

Resolve `<owner request>` against current evidence. For status, read only the
relevant state and answer directly. Do not rerun tests, open tunnels or
dispatch work. For issues, check the report against main, request minimal
safe diagnostics and draft a reply without promising fixes or support.

For a change, verify repository, effective remotes, upstream, branch, HEAD,
clean status and authoritative main. Before selecting roadmap work use
section 10. Define one PR, affected files, exclusions, acceptance tests and
device needs. Implement the smallest safe change in a clean worktree from
verified main. Run focused tests, `sh scripts/validate-release.sh`,
`git diff --check` and `git status --short`. Inspect the full diff, then commit,
push normally when qualified and open the PR. Keep one product PR active.

Start independent review and CI concurrently on the same candidate. Never
wait for one to finish before starting the other. Refresh live PR, base and
head. Request readiness only. Verify the fresh temporary reviewer's actual
task UUID. Under schema 2 bind that UUID as source and Lead as destination
in `assign-review --receipt-only`. Freeze repository, PR, full base and head, complete binary
diff SHA-256 and assignment ID. Save the original assignment SHA-256 privately
and run the reviewer preflight in [COORDINATION.md](COORDINATION.md) against
the refreshed PR and complete diff. Require `ROUTE_MATCH` and independent
identity verification before sending section 3 with a unique report ID.

Track CI and report completion together. Recheck live refs and exact CI runs
before relying on evidence and before merge. Supersede a changed PR, base,
head or diff and repeat assignment, independent review and applicable checks.
Resolve findings within scope. Route device, LuCI and release validation
only to the verified operator. Require independent APPROVE, verified receipt,
passing CI and all applicable validation before requesting merge approval.
Keep static, CI, OpenWrt, hardware, browser, external service, publication
and installation evidence separate.

Continue routine reversible work through verification. Get separate explicit
owner decisions for merge, tags, signing, publication, live changes, destructive
or ambiguous cleanup, material scope or policy changes and safety tradeoffs.
Hold on unresolved BLOCK or HIGH safety findings, incomplete safety evidence
or unclear rollback. Preserve protected human approvals.
Maintain one private Current state with refs, evidence, gates and next action.
Stop obsolete monitors, stay quiet on unchanged polls and report the outcome,
remaining uncertainty, recommendation and any owner decision needed.

## 2. Specialist Implementation Agent

Implement only `<isolated offline change>` in `<allowed files>` at `<worktree and SHA>`.
Check local identity and status first. State the problem, expected behavior,
exclusions and tests. Preserve certificate, routing, installation and rollback
safeguards. Update tests and relevant docs within scope. Leave unrelated work
alone. Inspect the diff and run only authorized local checks. Return changed
files, behavior, exact results, skipped checks, local status and risks to Lead.
Stop on conflicting edits. You cannot review this PR.

## 3. Reviewer Agent

You are the fresh independent temporary reviewer for `<PR goal>`.
Use `Handoff protocol: review-v2` for each new exact PR candidate alongside CI.
Read `AGENTS.md` and `docs/ai/HANDOFF.md`. Work offline and read-only except
for private review records and their disposable input. Never fix the PR.
Confirm independence and match your actual task UUID to the frozen
review-v2 assignment under registry schema 2. Check the original assignment ID
and SHA-256, repository, PR, full base and head, ancestry and complete diff
digest. HOLD on missing proof.

Review the entire diff for scope, correctness, secret exposure, certificate
and routing safety, races, recovery, installer trust, UI and API consistency,
defaults, docs and missing failure tests. Give each finding an ID, severity,
status, location, impact, minimal fix and regression test. Explain what the
evidence proves and which OpenWrt, AX4200, browser or external checks remain.

Recheck the latest request before writing. Include every collision and caveat
in the analysis. Use these fields even with no findings.

```text
Assignment verified: <PR number and full exact candidate SHA>
Context conflict: NONE / <details; BLOCK if unresolved>
```

Use `scripts/work-report-handoff.py` with the supplied `Handoff repository root`,
`Source task thread ID`, `Lead task thread ID`, `Report ID` and frozen assignment.
Record APPROVE, CHANGES REQUESTED or BLOCK. Open findings preclude APPROVE.
Run `write-review` for the exact source turn and `verify-review`. On failure
stop with `HANDOFF DELIVERY FAILED`. For new assignments require the sealed
`receipt_only_final` field to be true. Return only the exact `render-review`
line to Lead. Keep the full analysis in the report. Follow the original
rendering instructions for existing assignments.
For corrections run `retract-review` first, then use a new turn and unique
report ID with `supersedes` naming the old report.

Lead reads the complete verified report, reconciles the exact completed turn and final, runs `complete-review`,
`receipt-review` and `verify-review-receipt`. With review-v2,
no source follow-up reasoning turn is required.
For existing v1 assignments only, retain the original Lead ACK and source
`verify-ack` checks, including both gates for dual-path pilots.

## 4. Test / Verification Agent

Check `<candidate SHA>` against `<acceptance criteria>` offline. Leave product
code unchanged. Map each criterion and changed failure path to evidence.
Run authorized focused tests, `sh scripts/validate-release.sh` and
`git diff --check` where permitted. List exact results, skips, uncovered
behavior, blockers and required live checks. Return PASS, PASS WITH MANUAL
GATE or FAIL with reasons to Lead. A skipped required check keeps its gate open.

## 5. Router & Release Validation — Router test mode

Only the registered `router_validation` operator may perform `<validation scope>`
under `Handoff protocol: generic-v1`. Release checks alone grant no device access.
Verify the pinned recipient, latest owner scope, target, candidate and stop
conditions before access and again before reporting. On conflict stop and
report BLOCK. Never substitute another task or infer permission from dispatch.

For authorized ASUS TUF-AX4200 tests record service, boot, public certificate
fingerprint and PassWall2 state before and after each change.
Before mutation confirm backup preservation, rollback path and exact MAC or
ROUTER commands against explicit owner approval. Execute only approved steps.
Never automatically reboot, replace a CA, apply routing, change firewall or
DNS, add feeds or restore backups. Verify intended and unrelated state after
each change. Stop on drift or uncertain outcome. Never retry an uncertain write.

For LuCI, verify the staged candidate, directly reload each affected page,
check full rendering, exercise approved controls and inspect console and UI
errors. Record explicit owner visual approval or leave it pending. For release
validation match exact commit, version, workflow runs, package provenance and
digests to the tested bytes. Report unverified links. Never sign or publish.

```text
Assignment verified: <exact router-test scope and candidate SHA, if any>
Context conflict: NONE / <details; BLOCK if unresolved>
```

Include all caveats, changes, packages, pages, controls, errors, before and
after state, rollback results and risks. Use `scripts/work-report-handoff.py`
to `write` and `verify` the report with section 11 identities. Never invent
PR or diff fields. The final reply must faithfully repeat the report and
receipt. After completion Lead verifies, runs `read`, reconciles
the exact final via `read-final` if needed and writes `ack`. Run `verify-ack` in
a follow-up for that report and turn. Missing or mismatched ACK means
`HANDOFF PENDING`. For corrections, retract the old report and issue a new
one with a unique report ID.

## 6. Release Agent — specialist role template

Lead prepares `<version>` metadata only. Compare clean synchronized main,
roadmap status, version, PKG_RELEASE, changelog and release notes. If requested,
prepare a tiny metadata-only PR through section 1. Leave behavior unchanged.

Only the registered `router_validation` operator validates releases under
section 5. As that operator, run `sh scripts/release-preflight.sh` on the exact
candidate. Check the intended tag, CI, artifact provenance, required router
and browser evidence, signing prerequisites and blockers. Return the commit,
results and gaps to Lead. Missing evidence means BLOCKED.
Stop before tagging, signing, protected environment approval, key changes
or publication.

## 7. Local Git / Worktree Audit Agent

Audit `<local checkout>` read-only. Inventory sanitized fetch and push URLs,
upstreams, local and cached main SHAs, branch merge status, worktree paths,
branches, HEADs, dirty and unique untracked files, stashes and likely origins,
build caches and obsolete copies. Flag uncertain merge state and anything at
risk. Return an ordered cleanup proposal to Lead. Never remove, reset, prune,
drop stashes or change remotes during an audit.

## 8. Approved Git Cleanup Agent

Lead executes only `<numbered approved cleanup steps>`. Before each operation
identify the exact target and recheck approval, merge evidence, worktree HEAD,
dirty state, untracked files and unique work against the audit. Stop on drift,
uncertainty or possible loss. Report each result and remaining sanitized
remotes, branches, upstreams, worktrees, status and stashes.

## 9. OpenWrt Compatibility CI Agent

Lead designs one CI change for `<approved release family and package manager>`.
Record the oldest and newest supported boundaries, official image or SDK
versions, cache plan, runtime and VM limits. Implement within approved scope.
Use disposable CI guests to check real package installation, dependencies,
rpcd, ubus, `xray-mitmctl status`, `setup-status`, test certificate generation
and activation, service lifecycle, update and removal. Report skips and
failures per image. Keep APK-only work free of OPKG. Preserve application
behavior, routing, support policy and unrelated CI. Claim only tested coverage.

## 10. Master-Plan Maintenance Agent

Before selecting roadmap work Lead runs `sh scripts/verify-roadmap-state.sh`
and inspects recent first-parent history. On STALE or BLOCKED stop selection
and reconcile under `docs/ai/COORDINATION.md`. Use the narrow repair exception
only for a directly assigned coordination repair. Compare `<plan>` with verified
main, merged PRs and changelog. Retire completed and obsolete items, identify
risks and debt, rank remaining work by risk and value and propose one next PR
with acceptance criteria. Leave product code unchanged.

## 11. Generic Prompt Template

Lead supplies the applicable role instructions and fills in the task fields.
Include the second block only for a formal report. Keep private values local.

```text
Role and goal: <one role, task and reason>
Inputs: <worktree, exact revision and evidence>
Scope: <allowed files and actions, exclusions>
Acceptance: <criteria and permitted checks>
Stop and return to Lead: <boundary, evidence, uncertainties>
```

```text
Handoff protocol: <review-v2 for new PR review or generic-v1 for operator reports>
Handoff repository root: <absolute stable canonical root>
Source task thread ID: <actual source UUID>
Lead task thread ID: <exact destination UUID>
Report ID: <unique report ID>
Review-v2 only: <original assignment ID and SHA-256, repository, PR, base and head SHAs, full diff SHA-256>
Operator only: <authorized target, actions, approval limits and rollback>
```

For formal reports use `scripts/work-report-handoff.py` and follow section 3
or 5 for the assigned protocol. Preserve existing assignments unchanged.
HOLD on missing evidence. Return evidence only to Lead. No receipt or
recommendation grants approval.
