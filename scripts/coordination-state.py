#!/usr/bin/env python3
"""Read-only CI decisions and pinned operator or per-assignment review routing.

No network, scheduler, review, Git, signing or approval operations are performed.
CI callers supply fresh GitHub REST records. Routing callers supply a private
registry pinned by its original digest; a match never grants dispatch authority.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

MAX_BYTES = 1024 * 1024
MAX_AGE_SECONDS = 300
SHA = re.compile(r"[0-9a-f]{40}\Z")
ACTIVE = {"queued", "in_progress", "waiting", "requested", "pending"}
CONCLUSIONS = {"success", "failure", "cancelled", "timed_out", "skipped",
               "action_required", "neutral", "stale", "startup_failure"}
PERMANENT = {"lead", "router_validation"}
ROLES = PERMANENT | {"reviewer"}
DIGEST = re.compile(r"[0-9a-f]{64}\Z")


def review_matches(lead: str, reviewer: str, *, repository: str, pr: int,
                   base: str, head: str, diff_sha256: str, assignment_id: str,
                   assignment_sha256: str, receipt_only: bool = False) -> bool:
    """Compare live inputs to the original assign-review seal, without reading a report."""
    if (repository != "duuuude/xray-mitm-openwrt" or type(pr) is not int or pr <= 0
            or not SHA.fullmatch(base) or not SHA.fullmatch(head) or base == head
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", assignment_id)
            or not DIGEST.fullmatch(diff_sha256) or not DIGEST.fullmatch(assignment_sha256)):
        return False
    # This is the existing review-v2 assignment, not a second registry or a verdict.
    expected = {
        "schema": "xray-mitm-review/v2", "kind": "assignment",
        "source_task_id": reviewer, "destination_task_id": lead,
        "assignment_id": assignment_id, "repository": repository, "pr": pr,
        "base_sha": base, "candidate_sha": head, "diff_sha256": diff_sha256,
    }
    if receipt_only:
        expected["receipt_only_final"] = True
    encoded = json.dumps(expected, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest() == assignment_sha256


def routing_decision(registry: dict, role: str, task_id: str, **review) -> dict:
    """Schema 1 preserves historical bindings. Schema 2 has no standing reviewer."""
    invalid = {"state": "HOLD_ROUTING", "protected_authority": "NONE",
               "dispatch_authority": "NONE"}
    try:
        version, roles = registry["schema_version"], registry["roles"]
        if (set(registry) != {"schema_version", "roles"} or type(version) is not int
                or version not in (1, 2) or role not in ROLES or not isinstance(roles, dict)
                or set(roles) != (ROLES if version == 1 else PERMANENT)):
            return invalid
        ids = set(roles.values())
        if (len(ids) != len(roles)
                or any(not isinstance(i, str) or str(UUID(i)) != i for i in [*ids, task_id])):
            return invalid
        if version == 2 and role == "reviewer":
            if task_id in ids or not review_matches(roles["lead"], task_id, **review):
                return invalid
        elif review or task_id != roles[role]:
            return invalid
        return {"state": "ROUTE_MATCH", "role": role, "task_id": task_id,
                "protected_authority": "NONE", "dispatch_authority": "NONE"}
    except (KeyError, TypeError, ValueError, AttributeError):
        return invalid


def decision(snapshot: dict, repository: str, pr_number: int, head: str,
             base: str, run_ids: tuple[int, ...], now: datetime) -> dict:
    """Pure classification; malformed evidence never grants a gate."""
    def result(state: str, action: str) -> dict:
        return {"state": state, "monitor_action": action,
                "protected_authority": "NONE", "review_gate": "UNPROVEN"}

    invalid = result("HOLD_INVALID", "PAUSE_AND_REFRESH_EVIDENCE")
    try:
        if (not SHA.fullmatch(head) or not SHA.fullmatch(base)
                or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository)
                or type(pr_number) is not int or pr_number <= 0
                or not run_ids or len(set(run_ids)) != len(run_ids)
                or any(type(x) is not int or x <= 0 for x in run_ids)):
            return invalid
        observed = datetime.fromisoformat(snapshot["observed_at"].replace("Z", "+00:00"))
        if observed.utcoffset() is None or not 0 <= (now - observed).total_seconds() <= MAX_AGE_SECONDS:
            return invalid
        pr = snapshot["pr"]
        if (type(pr["number"]) is not int or pr["number"] != pr_number
                or pr["base"]["repo"]["full_name"] != repository
                or type(pr["merged"]) is not bool
                or pr["state"] not in {"open", "closed"}
                or not SHA.fullmatch(pr["head"]["sha"])
                or not SHA.fullmatch(pr["base"]["sha"])):
            return invalid
        if pr["head"]["sha"] != head:
            return result("STOP_SUPERSEDED", "STOP_AND_RECONCILE_ASSIGNMENT")
        if pr["merged"]:
            # Open PR merge_commit_sha can be a prediction, NOT a completed merge.
            if (pr["state"] != "closed" or not pr.get("merged_at")
                    or not SHA.fullmatch(pr.get("merge_commit_sha", ""))):
                return invalid
            if not isinstance(pr["merged_at"], str):
                return invalid
            merged_at = datetime.fromisoformat(pr["merged_at"].replace("Z", "+00:00"))
            if merged_at.utcoffset() is None or merged_at > observed:
                return invalid
            return result("STOP_MERGED", "STOP_AND_RECORD_MERGED_PR")
        if pr.get("merged_at"):
            return invalid
        if pr["state"] == "closed":
            return result("STOP_CLOSED", "STOP_AND_RECORD_CLOSED_PR")
        if pr["base"]["sha"] != base:
            return result("STOP_SUPERSEDED", "STOP_AND_RECONCILE_ASSIGNMENT")
        runs = snapshot["runs"]
        if (not isinstance(runs, list) or len(runs) != len(run_ids)
                or any(type(r["id"]) is not int for r in runs)
                or {r["id"] for r in runs} != set(run_ids)):
            return invalid
        terminal = []
        for run in runs:
            if (not isinstance(run["pull_requests"], list)
                    or any(not isinstance(p, dict) or type(p.get("number")) is not int
                           or p["number"] <= 0 for p in run["pull_requests"])):
                return invalid
            associations = [p for p in run["pull_requests"] if p["number"] == pr_number]
            if (run["repository"]["full_name"] != repository
                    or run["event"] != "pull_request" or run["head_sha"] != head
                    or len(associations) != 1
                    or associations[0]["head"]["sha"] != head
                    or associations[0]["base"]["sha"] != base):
                return invalid
            status, conclusion = run["status"], run["conclusion"]
            if status == "completed":
                if conclusion not in CONCLUSIONS:
                    return invalid
                terminal.append(conclusion)
            elif status not in ACTIVE or conclusion is not None:
                return invalid
        if any(c != "success" for c in terminal):
            return result("STOP_FAILED", "STOP_AND_INSPECT_EXISTING_FAILURE_EVIDENCE")
        if len(terminal) == len(run_ids):
            return result("STOP_CI_TERMINAL", "STOP_CI_POLLING_AND_CHECK_SEPARATE_REVIEW_GATES")
        return result("WAIT", "WAIT_FOR_EXISTING_RUNS")
    except (KeyError, TypeError, ValueError, AttributeError):
        return invalid


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--snapshot", type=Path)
    inputs.add_argument("--role-registry", type=Path)
    parser.add_argument("--registry-sha256")
    parser.add_argument("--role", choices=sorted(ROLES))
    parser.add_argument("--task-id")
    parser.add_argument("--assignment-id")
    parser.add_argument("--assignment-sha256")
    parser.add_argument("--receipt-only", action="store_true")
    parser.add_argument("--diff-sha256")
    parser.add_argument("--repository")
    parser.add_argument("--pr", type=int)
    parser.add_argument("--head")
    parser.add_argument("--base")
    parser.add_argument("--run-id", type=int, action="append")
    args = parser.parse_args()
    ci_args = (args.repository, args.pr, args.head, args.base, args.run_id)
    routing_args = (args.registry_sha256, args.role, args.task_id)
    assignment_args = (args.assignment_id, args.assignment_sha256, args.diff_sha256)
    if args.receipt_only and not all(assignment_args):
        parser.error("--receipt-only requires a complete review assignment")
    review = {}
    if args.role_registry:
        if not all(routing_args) or args.run_id is not None:
            parser.error("routing requires digest, role and task ID and forbids run IDs")
        if any(x is not None for x in assignment_args + ci_args[:4]):
            if args.role != "reviewer" or not all(assignment_args + ci_args[:4]):
                parser.error("only reviewer routing accepts a complete review assignment")
            review = dict(repository=args.repository, pr=args.pr, head=args.head, base=args.base,
                          diff_sha256=args.diff_sha256, assignment_id=args.assignment_id,
                          assignment_sha256=args.assignment_sha256, receipt_only=args.receipt_only)
    elif not all(x is not None for x in ci_args) or any(x is not None for x in routing_args + assignment_args):
        parser.error("CI mode requires repository, PR, head, base and run IDs only")
    try:
        with (args.role_registry or args.snapshot).open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("oversize")
        if args.role_registry and (not re.fullmatch(r"[0-9a-f]{64}", args.registry_sha256)
                                  or hashlib.sha256(raw).hexdigest() != args.registry_sha256):
            raise ValueError("registry changed")
        # Duplicate JSON fields would make identities ambiguous.
        def unique(pairs):
            obj = {}
            for key, value in pairs:
                if key in obj:
                    raise ValueError("duplicate field")
                obj[key] = value
            return obj
        snapshot = json.loads(raw, object_pairs_hook=unique)
        if args.role_registry:
            outcome = routing_decision(snapshot, args.role, args.task_id, **review)
        else:
            outcome = decision(snapshot, args.repository, args.pr, args.head, args.base,
                               tuple(args.run_id), datetime.now(timezone.utc))
    except (OSError, ValueError, RecursionError):
        if args.role_registry:
            outcome = {"state": "HOLD_ROUTING", "protected_authority": "NONE",
                       "dispatch_authority": "NONE"}
        else:
            outcome = {"state": "HOLD_INVALID", "monitor_action": "PAUSE_AND_REFRESH_EVIDENCE",
                       "protected_authority": "NONE", "review_gate": "UNPROVEN"}
    print(json.dumps(outcome, sort_keys=True))
    return 1 if outcome["state"] in {"HOLD_INVALID", "HOLD_ROUTING"} else 0


if __name__ == "__main__":
    sys.exit(main())
