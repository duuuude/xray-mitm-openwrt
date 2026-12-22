# Automation Plan

This document defines which parts of the Xray MITM OpenWrt engineering workflow should become deterministic repository automation.

## Objective

Reduce dependence on human or agent memory.

The rule is:

> If a process rule can be checked mechanically, encode it in a script or CI check.

AI should make engineering judgments. Automation should verify repeatable facts.

---

## Current initiative and stage boundary

`docs/ai/AUTONOMOUS_PR.md` defines the owner's staged, zero-additional-spend
autonomous PR initiative. Its Stage 0 reconciles durable documentation only.
The safe repository helper below is that initiative's Stage 1, and change-
aware PR verification/evidence follows as Stage 2; neither belongs in the
Stage 0 branch. Stage 3 then pilots a qualifying local, ChatGPT-subscription-
authenticated scriptable runtime. Do not begin an unattended controller
without its recorded invocation, authentication, billing, permission, and
task-replay go/no-go evidence. Follow the human-directed
[one main chat workflow](WORKFLOW.md) and keep all owner and real-system gates.

Existing GitHub Actions may run within their available free allowance.
Do not use separately billed model APIs, paid runners, or a ChatGPT login
session in CI merely to make the loop autonomous.

The numbered workstreams below describe reusable automation capabilities,
not the Stage 0–8 PR order of the autonomous initiative. In particular,
OpenWrt integration is a separate compatibility workstream, not that
initiative's Stage 3 runtime go/no-go.

---

## Workstream 1 — Local repository safety

The implemented `scripts/start-pr.sh` helper is the Stage 1 repository-safety
capability. Keep it aligned with the canonical repository, remotes, and current
state rules. If the helper participates in release work, verify that the
existing canonical-remote release-preflight behavior remains present.

Target command:

```text
scripts/start-pr.sh <branch-name> <workspace-root>/worktrees/<task>
```

The helper:

1. verify it is running from the canonical repository
2. verify authoritative remote configuration
3. verify `main` has no local changes
4. fetch the authoritative remote
5. require local `main` to match/fast-forward safely
6. reject an already-existing branch/worktree
7. create one feature branch
8. create one worktree
9. print branch, base commit, and path

It must never:

- delete branches
- reset dirty work
- force-push
- clean untracked files

Before using or changing it, require:

1. verification of the canonical repository, remotes, current branch, commit,
   upstream, and status
2. verification of the existing canonical-remote release-preflight behavior
   where relevant
3. creation of any new task worktree only under
   `<workspace-root>/worktrees/`

---

## Workstream 2 — PR verification

Implemented command on current `main`:

```text
scripts/check-pr.sh
```

The Stage 2 capability was implemented in merged PR #39. It detects changed
file categories, selects relevant validation, binds evidence to exact commits,
reports skipped checks and manual gates, suppresses candidate command output,
and rechecks the working-tree status and HEAD before returning a ready result.
It remains read-only and does not prove live router or browser behavior.

Examples:

```text
LuCI JS / rpcd / ACL changed
→ frontend tests
→ full validation
→ mark real browser test REQUIRED

PassWall2 helper changed
→ PassWall2 fixture tests
→ full validation
→ mark AX4200 routing test REQUIRED

installer changed
→ installer tests
→ full validation

docs only
→ exact base/candidate diff check
→ full repository validation
→ report Markdown rendering/link validation as SKIPPED when unavailable
```

Output should be machine-readable enough for an agent and human-readable enough for the owner.

Example final report:

```text
Focused tests: PASS
Full validation: PASS
git diff --check: PASS

Manual gates:
LuCI browser test: REQUIRED
AX4200 routing test: REQUIRED
Release test: not required
```

---

## Workstream 3 — OpenWrt integration CI

Add a real OpenWrt VM/QEMU compatibility layer.

For the currently supported family:

```text
oldest supported 25.12.x
latest supported 25.12.x
```

Test as much as practical of:

```text
real package installation
dependency resolution
rpcd loading
ubus RPC presence
xray-mitmctl status
setup status
certificate lifecycle in disposable state
service lifecycle
package update/removal
```

The VM does not replace AX4200 network testing. It fills the missing integration layer.

---

## Workstream 4 — Evidence generation

Have CI or a local script generate a PR evidence artifact containing:

```text
base commit
head commit
changed files
focused tests
full validation result
OpenWrt VM matrix
manual gates still required
```

This makes review evidence consistent.

---

## Workstream 5 — Release preflight

`release-preflight.sh` should remain non-destructive.

It may verify:

```text
main branch
clean tree
authoritative remote sync
version
PKG_RELEASE
changelog
tag absence
full validation
required evidence
```

It must stop before:

```text
tag creation
tag signing
push
release publication
production environment approval
```

---

## Workstream 6 — Build once, promote

Long-term release flow:

```text
merge approved source
→ build immutable candidate artifacts
→ sign with appropriate candidate/release process
→ install/test exact artifacts
→ owner approval
→ promote the same artifacts
```

Avoid testing one build and publicly publishing a separately rebuilt package when practical.

---

## What remains human/owner controlled

Keep explicit approval for:

```text
product defaults
recommended routing policy
live router routing changes
certificate replacement
reboot
merge
release signing
public release
destructive cleanup with uncertain unique state
```

The goal is not zero human involvement.

The goal is:

> automate repeatable mechanics; preserve human control over judgment and blast radius.
