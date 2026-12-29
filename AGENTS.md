# AGENTS.md

# Xray MITM OpenWrt — Agent Operating Rules

This file defines permanent rules for AI coding agents working on this repository.

Read this file before inspecting, editing, testing, staging, or proposing changes.

## 0. Code-first execution preference

Use one main chat, Development Lead — Owner Console, for owner requests,
decisions and results. Answer status directly without starting extra work.
Use temporary offline agents only when isolation or parallel work helps.
Verify their results. Ordinary helpers need no formal handoff.

Every PR candidate needs a fresh independent reviewer alongside CI. Exclude
the author, contributors, Lead and operator. Follow the schema 2 assignment
check in [COORDINATION.md](docs/ai/COORDINATION.md) before sending the review.
Only Lead and the separate `router_validation` operator have permanent roles.
Only the verified operator handles authorized device, LuCI and release validation.
Never contact the router from Lead. Keep approvals scoped and avoid repeated
requests for the same authorized work. See [WORKFLOW.md](docs/ai/WORKFLOW.md).

- For repeatable, objective work, prefer an existing tested script, CI check, API, or structured tool result over repeated agent interpretation. Turn a recurring manual check into a small, tested deterministic helper when that is simpler to maintain.
- Batch related status reads and use actual events or required checkpoints. Where scheduling supports it, wake the agent only for changes, failures, completion, or owner action; stay quiet when state is unchanged.
- Reserve model work for ambiguous evidence, independent review, diagnosis, design decisions, and concise communication. A script may gather or validate evidence but must not invent a recommendation or silently clear a gate.
- Do not add code for a one-off check when a simple command is cheaper and clearer. Keep outputs bounded and preserve exact candidate, run, artifact, and task identities.
- Speed or token savings never weaken safety checks, independent review, provenance, rollback, evidence boundaries, or explicit owner approvals. Unknown remains unproven.
- For multi-step work, maintain a task-scoped durable resume checkpoint: objective, exact refs and task/run IDs, completed evidence, remaining gates, and next safe action. Update it before switching tasks or stopping, and after material changes. Keep secrets out and do not commit local checkpoints.
- When a new owner or agent message arrives, classify whether it replaces, adds to, or only asks about the active task. Never silently abandon unfinished work. On resumption, read the checkpoint, refresh live state, reconcile the new message, and continue or explicitly report the blocker; a checkpoint alone never proves completion.
- Follow `docs/ai/COORDINATION.md` for the single Current state checkpoint and terminal/superseded monitor disposition. End owner updates with current result, next recommendation and owner action (or NONE). Stop obsolete monitors explicitly; a successful CI check never clears review or protected-operation gates.

## 1. Project

This repository implements a standalone Xray MITM Domain Fronting service for OpenWrt, with a LuCI management interface, certificate lifecycle management, optional PassWall2 routing integration, signed package distribution, conservative install/update behavior, and rollback/recovery paths for risky state changes.

Primary engineering principle:

> **Do not simplify safety mechanisms. Simplify what the user has to understand.**

## 2. Read current code first

Do not assume old plans describe the current implementation.

Always inspect current `main`. Confirm the exact package version, supported OpenWrt versions, routing defaults, Basic/Advanced labels, and service groups from current code/docs.

## 3. Authority and source of truth

Before editing:

1. confirm repository path
2. confirm branch
3. confirm commit
4. confirm configured remotes
5. confirm upstream/tracking branch
6. run `git status --short`

Do not assume a remote named `origin` is necessarily GitHub.

If Git topology is ambiguous, stop and report it before changing code.

## 4. Git rules

- Never implement feature work directly on `main`.
- One branch = one coherent change.
- One PR = one reviewable behavior or tightly coupled fix.
- Do not treat a master plan as one implementation task.
- Do not begin the next planned PR in the same branch.
- Do not refactor unrelated code during a focused fix.
- Do not force-push unless explicitly approved.
- Do not rewrite published release tags.
- Do not merge a PR without explicit owner approval.
- Do not create/publish a release without explicit owner approval.

If another issue is discovered:

```text
report it
→ explain impact
→ suggest a follow-up
→ do not implement it unless it blocks the assigned task
```

## 5. Worktree rules

A worktree is a disposable workspace for one branch.

Preferred model:

```text
canonical main checkout
+
one worktree per active task
```

Before removing a worktree, confirm merge state, dirty files, untracked files, and that no unique work will be lost.

Never remove a dirty or ambiguous worktree automatically.

## 6. Scope protocol

Before making changes, state:

```text
Problem:
Files likely affected:
Behavior expected to change:
Behavior explicitly out of scope:
Tests required:
Router impact:
```

Do not silently broaden scope.

At completion, stop after the assigned scope is done.

## 7. Architecture boundary

Preserve:

```text
LuCI
  ↓
rpcd / ucode
  ↓
xray-mitmctl
  ↓
internal helpers
```

LuCI must not directly execute privileged helpers under `/usr/libexec/xray-mitm/` without an explicitly reviewed architectural reason.

Keep `xray-mitmctl` as the public privileged command boundary.

## 8. Package architecture

Keep the existing package separation unless a clear package-level problem justifies changing it:

```text
xray-mitm
luci-app-xray-mitm
```

Do not introduce micro-packages merely to reduce file size.

## 9. Security rules

Never expose, print, copy into chat, commit, log, or include in screenshots:

- CA private keys
- package-signing private keys
- passwords
- VPN credentials
- subscription URLs
- API keys
- access/session tokens
- router backups
- secret environment values
- private certificate material

Allowed when necessary:

- public certificates
- public keys
- public fingerprints
- synthetic fixtures
- safe status metadata

Do not inspect secret-bearing files unless the assigned task genuinely requires it.

## 10. Certificate safety invariants

Quick/automatic setup must not:

- replace a valid existing CA
- overwrite custom configuration
- silently activate an existing manual candidate
- expose private key material

Private-key import belongs in Advanced behavior only.

Public certificate export must never include private-key material.

## 11. PassWall2 safety invariants

Preserve:

```text
inspect
→ validate
→ recover if required
→ stage privately
→ preview exact change
→ bind apply to exact token
→ backup
→ apply
→ bounded activation/restart
→ verify
→ rollback/recovery
```

Also preserve:

- unrelated user-created PassWall2 rules
- pending-change detection
- exact rollback constraints
- recovery markers
- prevention of concurrent unsafe apply
- refusal to apply MITM-dependent routing when MITM is unavailable
- localhost-only MITM listener assumptions

Do not make routing apply automatically from installation.

## 12. Router safety

Do not automatically:

- alter PassWall2 routing
- replace certificates
- generate a new CA over an existing valid CA
- install PassWall2
- add third-party feeds outside explicit task scope
- change global firewall/DNS
- reboot
- erase state
- restore an old backup over unknown newer state

Router changes must be:

```text
small
explicit
reversible
verified before/after
```

When giving the owner commands, label command blocks:

```text
MAC
ROUTER
```

## 13. Product defaults

Defaults are product policy.

Do not assume the maintainer's personal routing policy should automatically become the universal recommended default.

Changes to fallback/default VPN behavior, recommended service groups, MITM bundles, regional routing, or boot behavior must be called out explicitly as product decisions.

## 14. OpenWrt support

Do not equate installer acceptance with proven support.

Keep separate:

```text
accepted by installer
built successfully
integration-tested
hardware-tested
```

A release family is “supported” only when the project has a repeatable validation path for it.

## 15. Frontend rules

Keep LuCI simple.

Do not introduce React, Vue, Tailwind, SPA frameworks, frontend state libraries, or framework-like folder hierarchies.

Prefer small pure state helpers and minimal render helpers.

A smaller file is not automatically better architecture.

## 16. State-management rule

Derive product state once, then render it in multiple places.

Avoid recomputing setup readiness, routing configured/custom/recommended state, certificate readiness, PassWall2 readiness, or health state independently in several renderers.

Prefer pure shared helpers in `state.js`.

`state.js` should not perform RPC, network I/O, DOM operations, or router mutations.

## 17. Error handling

Errors are part of the API.

Prefer preserving structured errors through:

```text
helper
→ xray-mitmctl
→ rpcd
→ LuCI
```

Avoid degrading a structured error into an opaque JSON string.

## 18. Testing philosophy

Different tests prove different things:

```text
pure/unit test
        ↓
component/contract test
        ↓
real OpenWrt integration
        ↓
real AX4200 system test
        ↓
real external-service behavior
```

Do not claim one layer proves another.

## 19. Required validation

For code changes, run relevant focused tests plus:

```sh
sh scripts/validate-release.sh
git diff --check
git status --short
```

If a required validator is skipped, do not treat the release gate as fully green.

LuCI-affecting changes also require the real-browser gate:

- stage/install exact candidate
- directly reload affected page
- confirm full page renders
- exercise affected controls
- inspect browser console
- confirm no unintended CA/service/routing state change
- obtain explicit owner visual approval

CI alone is not sufficient for LuCI changes.

## 20. Router test evidence

When router testing applies, record:

```text
commit tested
package/candidate version
files or packages staged
pages tested
controls exercised
browser-console result
service state before/after
certificate state before/after
PassWall2 state before/after
rollback/recovery result when relevant
```

Do not report only “router test passed.”

## 21. Release discipline

Normal implementation agents must never:

- create signed tags
- publish GitHub Releases
- approve protected signing environments
- rotate production keys
- modify production secrets

Normal release flow:

```text
features/fixes merged
→ tiny release preparation
→ preflight
→ owner approval
→ signed tag
→ protected publish workflow
```

Do not turn a release branch into a feature branch.

## 22. Build/promotion principle

Long-term target:

> **Build once. Test that exact artifact. Promote that exact artifact.**

Do not assume source-level testing proves a later rebuilt package behaves identically.

## 23. AI-specific behavior

The normative adopted review-handoff v2 contract is `docs/ai/HANDOFF.md`.
NEW exact Git PR reviews use `Handoff protocol: review-v2`: frozen assignment,
structured report, generated final, Lead-observed terminal completion and one
deterministic receipt. No Reviewer ACK-verification reasoning turn is required.
Generic/non-Git reports use `Handoff protocol: generic-v1` and the v1
report/final/ACK procedure below. Existing v1 or dual-path pilot assignments
finish their originally assigned contract; never migrate, delete or rewrite
their records. Missing or ambiguous protocol/assignment evidence is HOLD,
not permission to silently fall back or infer a new assignment.
The generic v1 delivery/ACK instructions below apply only to generic-v1 and
existing v1 assignments. Fresh status, independent final reconciliation,
privacy, transport rejection and protected owner-gate rules apply to BOTH.
This adoption does not authorize merge, signing, release or router operations.

Do not optimize for amount of code generated.

Optimize for:

```text
smallest safe change
clear evidence
reviewability
rollbackability
```

When uncertain, stop and ask rather than inventing architecture.

Task/thread status is a live snapshot. Before claiming that a Work is active,
idle, or complete—or deciding to wait or continue—refresh that exact task with
`wait_threads` using `timeoutMs: 0` (or read it directly if that tool is
unavailable). Read the response shape for the tool actually used; the two
tools do not expose a shared status field:

- For `wait_threads`, find exactly one entry in `polls[]` whose
  `thread.id` matches the requested task, then read that entry's
  `latestTurn.status`.
- For `read_thread`, require the returned `thread.id` to match and
  `page.order` to be `newest_first`, then read `turns[0].status`. This response
  has no `latestTurn` field.

Say a task is active only when the extracted current-turn status is
`inProgress`. If there is no unique matching poll, no current turn/status, an
unexpected ordering, or any ambiguous response, report `UNPROVEN (status not
verified)` and do not infer status from `thread.status`, history, a heartbeat,
a cached thread list, title, summary, or memory. If the task is idle or its
latest turn is `completed`, inspect that latest completed turn before
describing its result.

If a delegated Reviewer or Router Validation turn fails because of an account
usage limit, keep its gate `PENDING`; that failure is not a review result or a
missing report. Record the exact task ID, turn ID, candidate, and reported reset
time in the resume checkpoint. Use one bounded follow-up at or after the
reset. Schedule only when requested. On that follow-up, refresh the exact task
and extract current-turn status using the tool-specific rules above. Do not
message while the extracted status is `inProgress`. If it is `completed`, inspect
the full final report. Send at most one self-contained continuation to the same
task only when the extracted current-turn status is exactly `failed`, its error
explicitly identifies the usage limit, and the reported reset time has passed.
An `idle` thread status, any unrelated failure, or missing/ambiguous status does
not authorize a retry; keep the gate pending and report the blocker. Never use
`thread.status` to decide whether to retry. Never use a different account or
task to bypass the limit, duplicate an active request, or ask the owner to relay
the report. If automatic follow-up cannot be scheduled or verified, tell the
owner that it remains pending and what action is needed.

For new review-v2 handoffs use `assign-review --receipt-only`, matching routing,
`verify-review` for the full report and `render-review` for the exact receipt line.
Lead reconciles the full report and completed turn before running
`complete-review`, `receipt-review` and `verify-review-receipt` per HANDOFF.md.
Keep original rendering for existing assignments.
The v1 read and ACK commands below apply only to generic-v1 and preserved
legacy contracts. Apply the identity, safety and reconciliation checks to both.

Before relying on a v1 handoff, verify the complete report from its durable local
artifact with `scripts/work-report-handoff.py read`. Every handoff request must
provide the exact canonical repository root, source task ID, destination Lead
task ID, and unique report ID. The source writes the immutable, git-ignored
artifact before attempting any native task notification. Report delivery
permits only private coordination writes. Any live validation requires
separate explicit scope for the registered operator. Development Lead must
match the receipt's source, destination,
report ID, candidate SHA when relevant, and content hash before relying on the
report. A task status, summary, final answer, native send receipt, or GitHub
review alone does not prove report delivery.

An artifact receipt arriving while the source task is still `inProgress` is
provisional, not a completed review gate. Wait for that exact task's latest turn
to complete, then verify and read the artifact again. Inspect that turn's final
message. If `read_thread` omits it, use `scripts/work-report-handoff.py
read-final` on the exact source task and turn in the local Codex session log;
if neither route exposes it, HOLD the gate. The source must confirm
the current assignment's PR and exact candidate before writing its report and
include any task collision, correction, or separate note in that same report.
An unresolved assignment conflict is `BLOCK`, never `APPROVE`. The final task
reply must faithfully repeat the report and receipt, without new material
findings or caveats. If the source discovers a correction after writing an
artifact, it must explicitly retract the earlier recommendation and deliver a
new, uniquely identified report; Lead holds the gate until that is done. A
final-message correction or extra caveat overrides an earlier artifact even
when that artifact passed integrity verification. Do not claim to have read a
final reply based on `wait_threads` status alone.

Delivery is not confirmed by the source's artifact or notification. After the
source turn completes and Lead reconciles the exact final message with the
verified report, Lead writes an immutable acknowledgment with
`scripts/work-report-handoff.py ack`. The acknowledgment binds the report and
final-turn hashes, candidate, and task IDs. The source checks it with
`verify-ack` in a follow-up turn before claiming the Lead received its report.
No acknowledgment or a mismatch means `HANDOFF PENDING`, not approval. Lead
must keep a quiet monitor covering both CI and source-task completion/receipt
until the acknowledgment is verified; a CI-only timer is insufficient. Never
ask the owner to relay either report or acknowledgment.

The durable artifact is the cross-account and incomplete-history source of
truth. Native `send_message_to_thread` is only a best-effort notification that
carries the artifact receipt, not the report's sole copy. If native task
history is unavailable after an account switch, do not ask the owner to copy
or relay the report; read and verify the artifact from the shared canonical
repository instead.

Do not treat a metadata-only task snapshot as a conversation transcript.
`wait_threads` may return `latestAssistantMessage: null`, and `read_thread`
may return `items: []`, even when a reply is visible in the task UI. These
fields do not prove the source Work did not answer or that the report was not
sent. If the available interface does not expose the message body, report
`UNPROVEN / REPORT CONTENT NOT EXPOSED` for that native projection and verify
the durable artifact instead. Only use `UNPROVEN / NOT DELIVERED` when the
artifact is absent and no prior artifact write/verification failure or
safety/policy rejection occurred; in that case, request artifact creation
once. Never ask the owner to copy or relay the report.


Before any handoff probe or send, identify the current source task ID and exact destination task ID; they must differ. Never test delivery by sending from Development Lead to its own task: that is a self-send, not a cross-task handoff. A valid transport probe originates in a distinct non-Lead task, uses a unique harmless marker, and is verified by reading that marker from the Lead task's actual conversation content. A successful tool response naming a thread is a routing receipt, not proof that the message body is visible. `wait_threads` cannot wait on the calling task; use `read_thread` for the current task.

Treat any safety/policy rejection as terminal for the rejected operation. Never
use the durable artifact helper as a fallback after a rejected native send: the
artifact must already exist and verify before notification is attempted. Do
not retry by using shell, CLI, app-server, encoded content, another
account/session, or another transport. A native notification
failure does not erase an already verified artifact; record
`NATIVE HANDOFF NOTIFICATION FAILED` and let Development Lead consume that
artifact directly. If artifact creation or verification fails, state exactly
`HANDOFF DELIVERY FAILED`, keep the gate blocked, and stop.

## 24. Completion report

At the end of an implementation task, provide:

```text
Scope completed
Files changed
Behavior changed
Tests run + exact results
Router changes, if any
Known limitations
Follow-up issues discovered
git status
```

Do not automatically proceed to the next task.

## 25. Golden workflow

After switching ChatGPT accounts, local project tokens, or Codex task contexts,
previous task memory and duplicate Works are not repository state. Refresh the
verified remote through the canonical workflow and run
`sh scripts/verify-roadmap-state.sh` before choosing the next roadmap item.
The guard verifies Git's effective fetch and push URLs after URL rewrites, then
fetches current `main` before comparing the recorded roadmap baseline.
An existing ancestor baseline stays valid across proven roadmap-only
bookkeeping chains. Other paths, including policy/security docs, remain
conservative. Treat `ROADMAP_STATE=STALE` or `BLOCKED` as a stop condition for
selecting new roadmap work: inspect the reported history and reconcile relevant
changes under `docs/ai/COORDINATION.md`. Do not create another plan-only PR just
because main has a new SHA. Directly assigned coordination repairs follow the
narrow exception in that contract; no release/review gate is waived.

```text
read current main
→ run sh scripts/verify-roadmap-state.sh
→ inspect its recent first-parent main history before selecting roadmap work
→ understand one problem
→ define scope
→ create branch/worktree
→ implement smallest change
→ test
→ inspect diff
→ normal feature-branch push if qualified
→ open one PR and start CI and independent review in parallel
→ router/browser test if required
→ owner approval to merge
→ merge only after approval
→ remove worktree only when clean and unambiguous
```

Both review and CI must apply to the current candidate before the owner merge decision. A
changed candidate requires fresh applicable validation and independent review.
Creating a normal PR or running CI is not itself an owner merge approval.

Apply the same transactional discipline to development that the project already applies to routing.
