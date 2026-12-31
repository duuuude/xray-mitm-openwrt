#!/usr/bin/env python3
"""Offline integration tests for the transactional PassWall2 helper."""

from __future__ import annotations

import hashlib
import base64
import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
HELPER = PROJECT / "xray-mitm/files/usr/libexec/xray-mitm/passwall2"
FAKE_COMMAND = PROJECT / "tests/fakes/openwrt_cmd.py"


BASE_CONFIG = """\
config global 'global'
\toption enabled '1'
\toption localhost_proxy '1'
\toption node 'main_shunt'
\toption node_socks_port '1070'

config nodes 'vpn_node'
\toption remarks 'Fixture VPN'
\toption type 'Xray'
\toption protocol 'vless'
\toption address 'private.fixture.invalid'
\toption uuid 'fixture-private-value-7391'

config nodes 'main_shunt'
\toption remarks 'Fixture shunt'
\toption type 'Xray'
\toption protocol '_shunt'
\toption shunt_group 'main_group'
\toption default_node 'vpn_node'
\toption existing_main '_direct'

config shunt_rules 'other_group_rule'
\toption remarks 'Other group stays in place'
\toption network 'tcp,udp'
\toption domain_list 'domain:other.fixture.invalid'
\toption group 'other_group'

config shunt_rules 'existing_main'
\toption remarks 'Existing main-group rule'
\toption network 'tcp,udp'
\toption domain_list 'domain:existing.fixture.invalid'
\toption group 'main_group'
"""

LEGACY_CONFIG = """\
config global 'global'
	option enabled '1'
	option localhost_proxy '0'
	option node 'v0iEAVtN'
	option node_socks_port '1070'

config nodes '2xExBSCp'
	option remarks '🇩🇪  𝔻𝔼『🎖』'
	option type 'Xray'
	option protocol 'vless'

config nodes 'sdt8MGIZ'
	option remarks 'MITM-DF'
	option type 'Xray'
	option protocol 'socks'
	option address '127.0.0.1'
	option port '10808'

config nodes 'v0iEAVtN'
	option remarks 'M Node'
	option type 'sing-box'
	option protocol '_shunt'
	option shunt_group 'IR'
	option default_node '2xExBSCp'
	option IR_Direct '_direct'

config shunt_rules 'Gemini_VPN'
	option remarks 'Gemini_VPN'
	option network 'tcp'
	option domain_list 'domain:gemini.google.com
domain:generativelanguage.googleapis.com
domain:accounts.google.com'
	option group 'IR'

config shunt_rules 'Google_MITM'
	option remarks 'Google_MITM'
	option network 'tcp'
	option domain_list 'geosite:google
domain:googlevideo.com'
	option group 'IR'

config shunt_rules 'IR_Direct'
	option remarks 'IR_Direct'
	option network 'tcp,udp'
	option domain_list 'geosite:ir
tanya.james-dean.net'
	option ip_list 'geoip:ir'
	option group 'IR'
"""


DEFAULT_REQUEST = {
    "shunt_node": "main_shunt",
    "vpn_node": "vpn_node",
    "gemini": True,
    "android_check": True,
    "youtube_control": True,
    "google_play": True,
    "google_mitm": True,
    "google_meet": True,
    "meta_mitm": False,
    "fastly_mitm": False,
    "iran_direct": True,
    "accounts_google": True,
    "set_default_vpn": True,
    "set_localhost_proxy_zero": True,
}


class PassWall2Fixture(unittest.TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(
            prefix="xray-mitm-tests-", dir="/tmp"
        )
        self.root = Path(self.temporary.name)
        for relative in (
            "etc/config",
            "etc/init.d",
            "usr/share/passwall2",
            "tmp",
            "var/lock",
            "fake-bin",
        ):
            (self.root / relative).mkdir(parents=True, exist_ok=True)

        self.config = self.root / "etc/config/passwall2"
        self.config.write_text(BASE_CONFIG, encoding="utf-8")
        self.config.chmod(0o600)
        self.original = self.config.read_bytes()

        app = self.root / "usr/share/passwall2/app.sh"
        app.write_text(
            "#!/bin/sh\n"
            "[ ! -e /dev/fd/9 ] || exit 70\n"
            "case \"${1:-}\" in\n"
            "  stop) touch \"$XRAY_MITM_TEST_ROOT/tmp/stopped\" ;;\n"
            "  start) rm -f \"$XRAY_MITM_TEST_ROOT/tmp/stopped\"; printf 'restart\\n' >>\"$XRAY_MITM_TEST_ROOT/tmp/restarts\" ;;\n"
            "  *) exit 64 ;;\n"
            "esac\n",
            encoding="utf-8",
        )
        app.chmod(0o755)

        init = self.root / "etc/init.d/passwall2"
        init.write_text(
            "#!/bin/sh\n"
            "touch \"$XRAY_MITM_TEST_ROOT/tmp/init-called\"\n"
            "exit 70\n",
            encoding="utf-8",
        )
        init.chmod(0o755)

        mitm_init = self.root / "etc/init.d/xray-mitm"
        mitm_init.write_text(
            "#!/bin/sh\n"
            "[ \"${1:-}\" = status ] || exit 64\n"
            "[ -e \"$XRAY_MITM_TEST_ROOT/tmp/mitm-running\" ]\n",
            encoding="utf-8",
        )
        mitm_init.chmod(0o755)
        (self.root / "tmp/mitm-running").touch()

        fake_bin = self.root / "fake-bin"
        for command in ("uci", "jsonfilter", "stat", "flock", "apk"):
            destination = fake_bin / command
            shutil.copyfile(FAKE_COMMAND, destination)
            destination.chmod(0o755)

        self.env = os.environ.copy()
        self.env["XRAY_MITM_TEST_ROOT"] = str(self.root)
        self.env["PATH"] = f"{fake_bin}:{self.env['PATH']}"
        self.env["XRAY_MITM_PASSWALL_RESTART_TIMEOUT"] = "2"
        runtime = self.root / "tmp/etc/passwall2"
        runtime.mkdir(parents=True)
        (runtime / "var").write_text('ACL_acl_default_node="main_shunt"\n')
        (fake_bin / "busybox").write_text(
            '#!/bin/sh\n'
            'case "$1" in\n'
            '  pgrep) test ! -e "$XRAY_MITM_TEST_ROOT/tmp/stopped" || exit 1; printf "123\\n" ;;\n'
            '  netstat) printf "tcp 0 0 127.0.0.1:1070 0.0.0.0:* LISTEN 123/xray\\n" ;;\n'
            '  *) exit 1 ;;\n'
            'esac\n'
        )
        (fake_bin / "busybox").chmod(0o755)
        (fake_bin / "timeout").write_text('#!/bin/sh\nshift 3\nexec "$@"\n')
        (fake_bin / "timeout").chmod(0o755)
        self.assets = self.root / "usr/share/v2ray"
        self.assets.mkdir(parents=True)
        (self.assets / "geoip.dat").touch()
        (self.assets / "geosite.dat").write_bytes(b"fixture")
        xray = self.root / "usr/bin/xray"
        xray.parent.mkdir(parents=True)
        xray.write_text(
            '#!/bin/sh\n'
            'test "$*" = "run -test -format=json -c /dev/stdin" || exit 1\n'
            'test "$ENABLE_DEPRECATED_GEOIP" = true || exit 1\n'
            'test "$ENABLE_DEPRECATED_GEOSITE" = true || exit 1\n'
            'probe=$(cat)\n'
            'for entry in geoip:fastly geosite:fastly geosite:reddit geosite:cnn; do\n'
            '  echo "$probe" | grep -q "$entry" || exit 1\n'
            'done\n'
            'test -f "$XRAY_LOCATION_ASSET/geoip.dat" || exit 1\n'
            'test ! -e "$XRAY_LOCATION_ASSET/reject" || exit 23\n'
        )
        xray.chmod(0o755)
        self.request_counter = 0

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def helper(
        self, *arguments: str, expected_status: int = 0
    ) -> tuple[subprocess.CompletedProcess[str], dict[str, object]]:
        result = subprocess.run(
            ["sh", str(HELPER), *arguments],
            env=self.env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(
            result.returncode,
            expected_status,
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}",
        )
        lines = [line for line in result.stdout.splitlines() if line.strip()]
        self.assertEqual(
            len(lines),
            1,
            f"helper must return exactly one JSON document; got {result.stdout!r}",
        )
        try:
            payload = json.loads(lines[0])
        except json.JSONDecodeError as exc:
            self.fail(f"helper returned invalid JSON: {exc}: {result.stdout!r}")
        self.assertIsInstance(payload, dict)
        return result, payload

    def request_file(self, overrides: dict[str, object] | None = None) -> Path:
        self.request_counter += 1
        suffix = f"T{self.request_counter:05d}"
        request_dir = self.root / "tmp" / f"xray-mitm-plan.{suffix}"
        request_dir.mkdir(mode=0o700)
        request = request_dir / "request.json"
        body = dict(DEFAULT_REQUEST)
        if overrides:
            body.update(overrides)
        request.write_text(json.dumps(body), encoding="utf-8")
        request.chmod(0o600)
        return request

    def uci(self, action: str, reference: str) -> str:
        result = subprocess.run(
            ["uci", "-c", str(self.config.parent), "-q", action, reference],
            env=self.env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.rstrip("\n")

    def restart_count(self) -> int:
        path = self.root / "tmp/restarts"
        return len(path.read_text(encoding="utf-8").splitlines()) if path.exists() else 0

    def restart_attempt_count(self) -> int:
        path = self.root / "tmp/restart-attempts"
        return len(path.read_text(encoding="utf-8").splitlines()) if path.exists() else 0

    def plan_all(self) -> dict[str, object]:
        _, payload = self.helper("plan", str(self.request_file()))
        self.assertTrue(payload["ok"])
        self.assertFalse(payload["no_change"])
        return payload

    def apply(self, token: str, timeout: float = 20.0) -> tuple[None, dict[str, object]]:
        _, queued = self.helper("apply", token)
        self.assertTrue(queued["ok"])
        self.assertTrue(queued["pending"])
        self.assertEqual(queued["transaction"], token)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            _, status = self.helper("activation-status", token)
            if status.get("pending") is True:
                time.sleep(0.05)
                continue
            self.assertTrue(status["ok"])
            result = status.get("result")
            self.assertIsInstance(result, dict)
            return None, result
        self.fail("background routing activation did not finish before the test deadline")

    def test_inspect_returns_only_non_secret_inventory(self) -> None:
        _, payload = self.helper("inspect")

        self.assertTrue(payload["ok"])
        self.assertTrue(payload["available"])
        self.assertTrue(payload["compatible"])
        self.assertTrue(payload["writable"])
        self.assertEqual(payload["package_manager"], "apk")
        self.assertEqual(payload["passwall2_present"], "present")
        self.assertEqual(payload["passwall2_schema"], "verified")
        self.assertEqual(payload["passwall2_inspect"], "available")
        self.assertEqual(payload["passwall2_plan_apply"], "enabled")
        self.assertEqual(payload["manual_routing_guide"], "available")
        self.assertTrue(payload["capabilities"]["plan"])
        self.assertTrue(payload["capabilities"]["apply"])
        self.assertEqual(payload["selected_shunt"], "main_shunt")
        self.assertEqual(payload["selected_vpn"], "vpn_node")
        self.assertEqual(payload["mitm_node"]["status"], "missing")
        self.assertEqual(payload["mitm_node"]["source"], "new")
        self.assertEqual(payload["mitm_node"]["endpoint"], "127.0.0.1:10808")
        serialized = json.dumps(payload, sort_keys=True)
        self.assertNotIn("fixture-private-value-7391", serialized)
        self.assertNotIn("private.fixture.invalid", serialized)
        self.assertNotIn("uuid", serialized.lower())
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.restart_count(), 0)

    def test_inspect_distinguishes_unknown_and_absent_passwall2(self) -> None:
        app = self.root / "usr/share/passwall2/app.sh"
        app.unlink()

        _, unknown = self.helper("inspect")
        self.assertEqual(unknown["passwall2_present"], "present")
        self.assertEqual(unknown["passwall2_schema"], "unknown")
        self.assertEqual(unknown["passwall2_inspect"], "available")
        self.assertEqual(unknown["passwall2_plan_apply"], "disabled")
        self.assertFalse(unknown["capabilities"]["plan"])
        self.assertIn("required files", unknown["error"])

        self.config.unlink()
        (self.root / "etc/init.d/passwall2").unlink()
        _, absent = self.helper("inspect")
        self.assertEqual(absent["passwall2_present"], "absent")
        self.assertEqual(absent["passwall2_schema"], "unknown")
        self.assertEqual(absent["passwall2_inspect"], "available")
        self.assertEqual(absent["passwall2_plan_apply"], "disabled")
        self.assertFalse(absent["capabilities"]["apply"])
        self.assertIn("not detected", absent["error"])

    def test_inspect_reports_unsupported_passwall2_schema(self) -> None:
        self.config.write_text(
            BASE_CONFIG.replace("config global 'global'", "config legacy 'global'"),
            encoding="utf-8",
        )

        _, inspection = self.helper("inspect")
        self.assertEqual(inspection["passwall2_present"], "present")
        self.assertEqual(inspection["passwall2_schema"], "unsupported")
        self.assertEqual(inspection["passwall2_inspect"], "available")
        self.assertEqual(inspection["passwall2_plan_apply"], "disabled")
        self.assertFalse(inspection["capabilities"]["plan"])
        self.assertIn("not one of the tested schemas", inspection["error"])

    def test_plan_fails_closed_when_node_inventory_is_empty(self) -> None:
        self.config.write_text(
            "config global 'global'\n"
            "\toption enabled '1'\n",
            encoding="utf-8",
        )
        self.config.chmod(0o600)
        self.original = self.config.read_bytes()

        _, inspection = self.helper("inspect")
        self.assertTrue(inspection["available"])
        self.assertEqual(inspection["passwall2_schema"], "verified")
        self.assertFalse(inspection["compatible"])
        self.assertEqual(inspection["passwall2_plan_apply"], "disabled")
        self.assertFalse(inspection["capabilities"]["plan"])

        _, blocked = self.helper(
            "plan", str(self.request_file()), expected_status=69
        )
        self.assertFalse(blocked["ok"])
        self.assertEqual(blocked["error"], "unsupported_capability")
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.restart_count(), 0)

    def test_inspect_fails_closed_when_node_inventory_is_truncated(self) -> None:
        with self.config.open("a", encoding="utf-8") as config:
            for index in range(128):
                config.write(
                    f"\nconfig nodes 'extra_target_{index:03d}'\n"
                    "\toption remarks 'Fixture extra target'\n"
                    "\toption type 'Xray'\n"
                    "\toption protocol 'vless'\n"
                )
        self.original = self.config.read_bytes()

        # Keep this boundary regression fast on CI: the normal fake UCI parser
        # reparses the 129-node file for every option query. This fixture emits
        # the same valid inventory from a tiny shell-backed UCI surface.
        fast_bin = self.root / "fast-bin"
        fast_bin.mkdir()
        fast_uci = fast_bin / "uci"
        fast_uci.write_text(
            "#!/bin/sh\n"
            "while [ \"$#\" -gt 0 ]; do\n"
            "  case \"$1\" in\n"
            "    -c|-P|-t) shift 2 ;;\n"
            "    -q) shift ;;\n"
            "    *) break ;;\n"
            "  esac\n"
            "done\n"
            "action=${1:-}\n"
            "reference=${2:-}\n"
            "case \"$action\" in\n"
            "  changes) exit 0 ;;\n"
            "  show)\n"
            "    [ \"$reference\" = passwall2 ] || exit 1\n"
            "    printf '%s\\n' passwall2.global=global passwall2.vpn_node=nodes passwall2.main_shunt=nodes\n"
            "    index=0\n"
            "    while [ \"$index\" -lt 128 ]; do\n"
            "      printf 'passwall2.extra_target_%03d=nodes\\n' \"$index\"\n"
            "      index=$((index + 1))\n"
            "    done\n"
            "    exit 0\n"
            "    ;;\n"
            "  get)\n"
            "    case \"$reference\" in\n"
            "      'passwall2.@global[0]') printf global ;;\n"
            "      'passwall2.@global[0].node') printf main_shunt ;;\n"
            "      'passwall2.main_shunt') printf nodes ;;\n"
            "      'passwall2.main_shunt.protocol') printf _shunt ;;\n"
            "      'passwall2.main_shunt.shunt_group') printf main_group ;;\n"
            "      'passwall2.main_shunt.default_node') printf vpn_node ;;\n"
            "      'passwall2.main_shunt.remarks') printf 'Fixture shunt' ;;\n"
            "      'passwall2.vpn_node') printf nodes ;;\n"
            "      'passwall2.vpn_node.protocol') printf vless ;;\n"
            "      'passwall2.vpn_node.type') printf Xray ;;\n"
            "      'passwall2.vpn_node.remarks') printf 'Fixture VPN' ;;\n"
            "      'passwall2.extra_target_'*)\n"
            "        case \"$reference\" in\n"
            "          *.protocol) printf vless ;;\n"
            "          *.type) printf Xray ;;\n"
            "          *.remarks) printf 'Fixture extra target' ;;\n"
            "          *) exit 1 ;;\n"
            "        esac\n"
            "        ;;\n"
            "      *) exit 1 ;;\n"
            "    esac\n"
            "    exit 0\n"
            "    ;;\n"
            "  *) exit 1 ;;\n"
            "esac\n",
            encoding="utf-8",
        )
        fast_uci.chmod(0o755)
        self.env["PATH"] = f"{fast_bin}:{self.env['PATH']}"

        _, inspection = self.helper("inspect")
        self.assertTrue(inspection["truncated"])
        self.assertTrue(inspection["compatible"])
        self.assertEqual(inspection["passwall2_schema"], "verified")
        self.assertEqual(inspection["passwall2_plan_apply"], "disabled")
        self.assertFalse(inspection["capabilities"]["plan"])
        self.assertFalse(inspection["capabilities"]["apply"])

        _, blocked = self.helper(
            "plan", str(self.request_file()), expected_status=69
        )
        self.assertFalse(blocked["ok"])
        self.assertEqual(blocked["error"], "unsupported_capability")
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.restart_count(), 0)

    def test_inspect_requires_complete_managed_bundle_contents(self) -> None:
        _, plan = self.helper("plan", str(self.request_file({
            "meta_mitm": True,
            "fastly_mitm": True,
        })))
        self.apply(str(plan["token"]))

        _, complete = self.helper("inspect")
        for bundle in (
            "gemini",
            "android_check",
            "youtube_control",
            "google_play",
            "google_mitm",
            "google_meet",
            "meta_mitm",
            "fastly_mitm",
            "iran_direct",
            "accounts_google",
        ):
            with self.subTest(bundle=bundle):
                self.assertTrue(complete["routing_state"][bundle])

        self.uci(
            "set",
            "passwall2.xray_mitm_vpn_overrides.domain_list="
            "domain:gemini.google.com",
        )
        self.uci(
            "set",
            "passwall2.xray_mitm_services.ip_list=geoip:not-fastly",
        )
        _, partial = self.helper("inspect")
        self.assertFalse(partial["routing_state"]["gemini"])
        self.assertFalse(partial["routing_state"]["google_play"])
        self.assertFalse(partial["routing_state"]["accounts_google"])
        self.assertTrue(partial["routing_state"]["google_mitm"])
        self.assertTrue(partial["routing_state"]["meta_mitm"])
        self.assertFalse(partial["routing_state"]["fastly_mitm"])

    def test_inspect_rejects_managed_rules_with_wrong_targets(self) -> None:
        _, plan = self.helper("plan", str(self.request_file({
            "meta_mitm": True,
            "fastly_mitm": True,
        })))
        self.apply(str(plan["token"]))

        self.uci(
            "set",
            "passwall2.main_shunt.xray_mitm_vpn_overrides=other_group_rule",
        )
        self.uci(
            "set",
            "passwall2.main_shunt.xray_mitm_services=vpn_node",
        )
        self.uci(
            "set",
            "passwall2.main_shunt.xray_mitm_regional_direct=vpn_node",
        )
        _, inspection = self.helper("inspect")
        self.assertFalse(inspection["routing_state"]["gemini"])
        self.assertFalse(inspection["routing_state"]["google_mitm"])
        self.assertFalse(inspection["routing_state"]["meta_mitm"])
        self.assertFalse(inspection["routing_state"]["fastly_mitm"])
        self.assertFalse(inspection["routing_state"]["iran_direct"])

    def test_inspect_rejects_empty_or_invalid_managed_groups(self) -> None:
        _, plan = self.helper("plan", str(self.request_file({
            "meta_mitm": True,
            "fastly_mitm": True,
        })))
        self.apply(str(plan["token"]))

        for bad_group in ("", "invalid.group"):
            with self.subTest(group=bad_group):
                for section in (
                    "main_shunt",
                    "xray_mitm_vpn_overrides",
                    "xray_mitm_services",
                    "xray_mitm_regional_direct",
                ):
                    option = "shunt_group" if section == "main_shunt" else "group"
                    self.uci("set", f"passwall2.{section}.{option}={bad_group}")
                _, inspection = self.helper("inspect")
                self.assertFalse(inspection["routing_state"]["gemini"])
                self.assertFalse(inspection["routing_state"]["google_mitm"])
                self.assertFalse(inspection["routing_state"]["iran_direct"])

    def test_inspect_recognizes_complete_compatible_legacy_rules(self) -> None:
        active_legacy = LEGACY_CONFIG.replace(
            "\toption IR_Direct '_direct'",
            "\toption IR_Direct '_direct'\n"
            "\toption Gemini_VPN '2xExBSCp'\n"
            "\toption Google_MITM 'sdt8MGIZ'",
        )
        self.config.write_text(active_legacy, encoding="utf-8")
        self.original = self.config.read_bytes()

        _, inspection = self.helper("inspect")
        self.assertEqual(inspection["selected_vpn"], "2xExBSCp")
        self.assertTrue(inspection["routing_state"]["gemini"])
        self.assertTrue(inspection["routing_state"]["accounts_google"])
        self.assertTrue(inspection["routing_state"]["google_mitm"])
        self.assertTrue(inspection["routing_state"]["iran_direct"])
        self.assertFalse(inspection["routing_state"]["android_check"])
        self.assertFalse(inspection["routing_state"]["youtube_control"])
        self.assertFalse(inspection["routing_state"]["google_meet"])
        self.assertFalse(inspection["routing_state"]["meta_mitm"])
        self.assertFalse(inspection["routing_state"]["fastly_mitm"])

    def test_inspect_rejects_invalid_legacy_groups(self) -> None:
        active_legacy = LEGACY_CONFIG.replace(
            "\toption IR_Direct '_direct'",
            "\toption IR_Direct '_direct'\n"
            "\toption Gemini_VPN '2xExBSCp'\n"
            "\toption Google_MITM 'sdt8MGIZ'",
        )
        self.config.write_text(active_legacy, encoding="utf-8")
        self.original = self.config.read_bytes()

        for section in ("v0iEAVtN", "Gemini_VPN", "Google_MITM", "IR_Direct"):
            option = "shunt_group" if section == "v0iEAVtN" else "group"
            self.uci("set", f"passwall2.{section}.{option}=invalid.group")
        _, inspection = self.helper("inspect")
        self.assertFalse(inspection["routing_state"]["gemini"])
        self.assertFalse(inspection["routing_state"]["google_mitm"])
        self.assertFalse(inspection["routing_state"]["iran_direct"])

    def test_plan_apply_and_exact_rollback(self) -> None:
        plan = self.plan_all()
        token = str(plan["token"])

        self.assertEqual(self.config.read_bytes(), self.original)
        operation_kinds = [item["kind"] for item in plan["operations"]]
        self.assertEqual(operation_kinds[:4], [
            "upsert_local_socks_node", "upsert_rule", "upsert_rule", "upsert_rule"
        ])
        staged = (
            self.root
            / "tmp/xray-mitm-passwall2-plans"
            / f"{token}.stage/config/passwall2"
        )
        staged_text = staged.read_text(encoding="utf-8")
        vpn_domains = self._uci_from_path(
            staged.parent, "get", "passwall2.xray_mitm_vpn_overrides.domain_list"
        )
        self.assertNotIn("googlevideo.com", vpn_domains)
        self.assertIn("domain:googlevideo.com", staged_text)
        self.assertEqual(vpn_domains.splitlines(), [
            "domain:gemini.google.com",
            "domain:generativelanguage.googleapis.com",
            "domain:connectivitycheck.gstatic.com",
            "domain:connectivitycheck.android.com",
            "domain:clients3.google.com",
            "domain:www.youtube.com",
            "domain:youtubei.googleapis.com",
            "domain:youtube.googleapis.com",
            "domain:accounts.youtube.com",
            "domain:accounts.google.com",
            "domain:play.google.com",
            "domain:play.googleapis.com",
            "domain:play-fe.googleapis.com",
            "domain:android.clients.google.com",
            "domain:android.googleapis.com",
            "domain:checkin.googleapis.com",
            "domain:firebaseinstallations.googleapis.com",
            "domain:oauth2.googleapis.com",
            "domain:mtalk.google.com",
            "domain:dl.google.com",
            "domain:update.googleapis.com",
            "domain:clientservices.googleapis.com",
            "domain:clients4.google.com",
            "domain:optimizationguide-pa.googleapis.com",
            "domain:ssl.gstatic.com",
            "domain:redirector.gvt1.com",
            "domain:play-lh.googleusercontent.com",
            "domain:dns.google",
            "domain:dns.google.com",
        ])
        staged_order = self._section_order(staged.parent)
        managed_order = ["xray_mitm_vpn_overrides", "xray_mitm_services", "xray_mitm_regional_direct"]
        self.assertEqual(
            [name for name in staged_order if name in managed_order], managed_order
        )
        self.assertLess(
            staged_order.index("xray_mitm_regional_direct"), staged_order.index("existing_main")
        )

        _, applied = self.apply(token)
        self.assertTrue(applied["ok"])
        self.assertTrue(applied["changed"])
        self.assertEqual(applied["transaction"], token)
        self.assertTrue(applied["rollback_available"])
        self.assertEqual(self.restart_count(), 1)
        self.assertFalse((self.root / "tmp/init-called").exists())
        self.assertEqual(self.uci("get", "passwall2.@global[0].localhost_proxy"), "0")
        self.assertEqual(self.uci("get", "passwall2.xray_mitm_socks.address"), "127.0.0.1")
        self.assertEqual(self.uci("get", "passwall2.xray_mitm_socks.port"), "10808")
        self.assertEqual(self.uci("get", "passwall2.main_shunt.xray_mitm_vpn_overrides"), "vpn_node")
        self.assertEqual(self.uci("get", "passwall2.main_shunt.xray_mitm_services"), "xray_mitm_socks")
        self.assertEqual(self.uci("get", "passwall2.main_shunt.xray_mitm_regional_direct"), "_direct")
        self.assertEqual(self.uci("get", "passwall2.xray_mitm_regional_direct.network"), "tcp,udp")
        self.assertEqual(self.uci("get", "passwall2.xray_mitm_regional_direct.ip_list"), "geoip:ir")
        self.assertEqual(self.uci("get", "passwall2.xray_mitm_vpn_overrides.remarks"), "VPN Overrides")
        self.assertEqual(self.uci("get", "passwall2.xray_mitm_services.remarks"), "MITM-Compatible Services")
        self.assertEqual(self.uci("get", "passwall2.xray_mitm_regional_direct.remarks"), "Regional Direct Access")
        self.assertIn(
            "domain:accounts.google.com",
            self.uci("get", "passwall2.xray_mitm_vpn_overrides.domain_list"),
        )

        _, rolled_back = self.helper("rollback", token)
        self.assertTrue(rolled_back["ok"])
        self.assertTrue(rolled_back["rolled_back"])
        self.assertEqual(self.restart_count(), 2)
        self.assertEqual(self.config.read_bytes(), self.original)
        state = self.root / "etc/xray-mitm/passwall2-routing"
        self.assertFalse((state / "recovery").exists())
        self.assertFalse((state / "last-transaction").exists())
        self.assertFalse((state / "backups" / f"{token}.passwall2").exists())
        self.assertFalse((state / "transactions" / f"{token}.meta").exists())

    def test_pending_changes_refuse_plan_without_touching_live_file(self) -> None:
        for package in ("passwall2", "firewall"):
            with self.subTest(package=package):
                pending = self.config.parent / f".pending-{package}"
                pending.write_text("fixture\n", encoding="utf-8")
                _, inspection = self.helper("inspect")
                self.assertTrue(inspection["pending_changes"])
                self.assertEqual(inspection["passwall2_plan_apply"], "disabled")
                self.assertFalse(inspection["capabilities"]["plan"])
                self.assertFalse(inspection["capabilities"]["apply"])
                _, payload = self.helper(
                    "plan", str(self.request_file()), expected_status=73
                )
                self.assertFalse(payload["ok"])
                self.assertEqual(payload["error"], "pending_changes")
                self.assertEqual(self.config.read_bytes(), self.original)
                self.assertEqual(self.restart_count(), 0)
                pending.unlink()

    def test_apply_refuses_google_route_when_mitm_stopped(self) -> None:
        plan = self.plan_all()
        token = str(plan["token"])
        self.assertTrue(plan["requires_mitm_running"])
        (self.root / "tmp/mitm-running").unlink()

        _, payload = self.apply(token)

        self.assertFalse(payload["ok"])
        self.assertEqual(payload["error"], "mitm_not_running")
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.restart_count(), 0)

    def test_apply_without_google_route_allows_stopped_mitm(self) -> None:
        _, plan = self.helper(
            "plan", str(self.request_file({
                "google_mitm": False, "google_meet": False
            }))
        )
        self.assertFalse(plan["requires_mitm_running"])
        (self.root / "tmp/mitm-running").unlink()

        _, applied = self.apply(str(plan["token"]))

        self.assertTrue(applied["ok"])
        self.assertEqual(self.restart_count(), 1)

    def test_apply_returns_pending_before_slow_restart_finishes(self) -> None:
        app = self.root / "usr/share/passwall2/app.sh"
        restart_started = self.root / "tmp/restart-started"
        restart_release = self.root / "tmp/restart-release"
        app.write_text(
            "#!/bin/sh\n"
            "case \"${1:-}\" in\n"
            "  stop) touch \"$XRAY_MITM_TEST_ROOT/tmp/stopped\" ;;\n"
            "  start) rm -f \"$XRAY_MITM_TEST_ROOT/tmp/stopped\"; touch \"$XRAY_MITM_TEST_ROOT/tmp/restart-started\"; "
            "while [ ! -e \"$XRAY_MITM_TEST_ROOT/tmp/restart-release\" ]; do sleep 0.05; done; "
            "printf 'restart\\n' >>\"$XRAY_MITM_TEST_ROOT/tmp/restarts\" ;;\n"
            "  *) exit 64 ;;\n"
            "esac\n",
            encoding="utf-8",
        )
        app.chmod(0o755)
        token = str(self.plan_all()["token"])
        process = subprocess.Popen(
            ["sh", str(HELPER), "apply", token],
            env=self.env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        try:
            # Hold the restart at a deterministic point. The request must return
            # and expose a pending transaction before the worker is released.
            deadline = time.monotonic() + 5
            while not restart_started.exists():
                if time.monotonic() >= deadline:
                    self.fail("background routing activation did not reach restart")
                time.sleep(0.05)
            self.assertIsNotNone(
                process.poll(),
                "apply must return while the asynchronous restart is held",
            )
            stdout, stderr = process.communicate(timeout=5)
            self.assertEqual(
                process.returncode,
                0,
                f"stdout:\n{stdout}\nstderr:\n{stderr}",
            )
            lines = [line for line in stdout.splitlines() if line.strip()]
            self.assertEqual(len(lines), 1, stdout)
            queued = json.loads(lines[0])
            self.assertTrue(queued["ok"])
            self.assertTrue(queued["pending"])
            self.assertEqual(queued["transaction"], token)

            _, pending = self.helper("activation-status", token)
            self.assertTrue(pending["pending"])
        finally:
            restart_release.touch()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)

        # The request was already queued above; wait for its recorded outcome.
        applied = None
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            _, status = self.helper("activation-status", token)
            if status.get("pending"):
                time.sleep(0.05)
                continue
            applied = status["result"]
            break
        self.assertIsInstance(applied, dict)
        self.assertTrue(applied["ok"])
        self.assertEqual(self.restart_count(), 1)
        activation_dir = self.root / "etc/xray-mitm/passwall2-routing/activations"
        # The worker publishes the result before removing its pending marker.
        pending_file = activation_dir / f"{token}.pending"
        deadline = time.monotonic() + 2
        while pending_file.exists() and time.monotonic() < deadline:
            time.sleep(0.05)
        self.assertFalse(pending_file.exists())
        result_file = activation_dir / f"{token}.result"
        self.assertTrue(result_file.exists())
        self.assertEqual(result_file.stat().st_mode & 0o777, 0o600)

    def test_completed_activation_results_are_bounded_and_pending_is_preserved(self) -> None:
        plan = self.plan_all()
        token = str(plan["token"])
        activation_dir = self.root / "etc/xray-mitm/passwall2-routing/activations"
        activation_dir.mkdir(mode=0o700, exist_ok=True)

        old_tokens = [letter * 64 for letter in ("a", "b", "c", "d")]
        for index, old_token in enumerate(old_tokens):
            result_file = activation_dir / f"{old_token}.result"
            result_file.write_text(
                json.dumps({
                    "ok": True,
                    "pending": False,
                    "transaction": old_token,
                    "result": {
                        "ok": True,
                        "changed": False,
                        "transaction": old_token,
                        "service_action": "none",
                        "rollback_available": False,
                    },
                }),
                encoding="utf-8",
            )
            result_file.chmod(0o600)
            os.utime(result_file, (1_000_000 + index, 1_000_000 + index))

        pending_token = "e" * 64
        pending_file = activation_dir / f"{pending_token}.pending"
        pending_file.write_text("pid=999999\n", encoding="utf-8")
        pending_file.chmod(0o600)

        worker = subprocess.run(
            ["sh", str(HELPER), "apply-worker", token],
            env=self.env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(worker.returncode, 0, worker.stdout + worker.stderr)

        result_files = list(activation_dir.glob("*.result"))
        self.assertEqual(len(result_files), 3)
        current_result = activation_dir / f"{token}.result"
        self.assertTrue(current_result.exists())
        self.assertTrue(pending_file.exists())
        self.assertFalse((activation_dir / f"{old_tokens[0]}.result").exists())
        self.assertFalse((activation_dir / f"{old_tokens[1]}.result").exists())

        allowed_outer = {"ok", "pending", "transaction", "result"}
        allowed_inner = {
            "ok", "changed", "transaction", "post_hash", "service_action",
            "rollback_available", "error", "message",
        }
        for result_file in result_files:
            self.assertEqual(result_file.stat().st_mode & 0o777, 0o600)
            payload = json.loads(result_file.read_text(encoding="utf-8"))
            self.assertTrue(set(payload).issubset(allowed_outer))
            self.assertTrue(set(payload["result"]).issubset(allowed_inner))
            serialized = result_file.read_text(encoding="utf-8")
            self.assertNotIn("fixture-private-value-7391", serialized)
            self.assertNotIn("private.fixture.invalid", serialized)
            self.assertNotIn("domain_list", serialized)

    def test_hung_candidate_restart_is_bounded_and_restores_previous_config(self) -> None:
        app = self.root / "usr/share/passwall2/app.sh"
        app.write_text(
            "#!/bin/sh\n"
            "[ ! -e /dev/fd/9 ] || exit 70\n"
            "case \"${1:-}\" in\n"
            "  stop) touch \"$XRAY_MITM_TEST_ROOT/tmp/stopped\" ;;\n"
            "  start)\n"
            "    rm -f \"$XRAY_MITM_TEST_ROOT/tmp/stopped\"\n"
            "    printf 'attempt\\n' >>\"$XRAY_MITM_TEST_ROOT/tmp/restart-attempts\"\n"
            "    if grep -q xray_mitm_vpn_overrides \"$XRAY_MITM_TEST_ROOT/etc/config/passwall2\"; then\n"
            "      sleep 10\n"
            "    fi\n"
            "    printf 'restart\\n' >>\"$XRAY_MITM_TEST_ROOT/tmp/restarts\"\n"
            "    ;;\n"
            "  *) exit 64 ;;\n"
            "esac\n",
            encoding="utf-8",
        )
        app.chmod(0o755)
        self.env["XRAY_MITM_PASSWALL_RESTART_TIMEOUT"] = "1"

        plan = self.plan_all()
        started = time.monotonic()
        _, payload = self.apply(str(plan["token"]), timeout=12)
        elapsed = time.monotonic() - started

        self.assertLess(elapsed, 10)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["error"], "service_restart_failed")
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.restart_count(), 1)
        self.assertEqual(self.restart_attempt_count(), 2)
        state = self.root / "etc/xray-mitm/passwall2-routing"
        self.assertFalse((state / "recovery").exists())
        self.assertFalse((state / "backups" / f"{plan['token']}.passwall2").exists())

    def test_started_runtime_is_accepted_when_app_returns_nonzero(self) -> None:
        app = self.root / "usr/share/passwall2/app.sh"
        app.write_text(
            "#!/bin/sh\n"
            "[ ! -e /dev/fd/9 ] || exit 70\n"
            "case \"${1:-}\" in\n"
            "  stop) touch \"$XRAY_MITM_TEST_ROOT/tmp/stopped\" ;;\n"
            "  start)\n"
            "    rm -f \"$XRAY_MITM_TEST_ROOT/tmp/stopped\"\n"
            "    printf 'restart\\n' >>\"$XRAY_MITM_TEST_ROOT/tmp/restarts\"\n"
            "    exit 1\n"
            "    ;;\n"
            "  *) exit 64 ;;\n"
            "esac\n",
            encoding="utf-8",
        )
        app.chmod(0o755)

        plan = self.plan_all()
        _, applied = self.apply(str(plan["token"]))

        self.assertTrue(applied["ok"])
        self.assertEqual(self.restart_count(), 1)
        self.assertFalse((self.root / "etc/xray-mitm/passwall2-routing/recovery").exists())

    def test_second_hung_restart_is_not_retried_by_exit_recovery(self) -> None:
        app = self.root / "usr/share/passwall2/app.sh"
        app.write_text(
            "#!/bin/sh\n"
            "[ ! -e /dev/fd/9 ] || exit 70\n"
            "case \"${1:-}\" in\n"
            "  stop) touch \"$XRAY_MITM_TEST_ROOT/tmp/stopped\" ;;\n"
            "  start)\n"
            "    rm -f \"$XRAY_MITM_TEST_ROOT/tmp/stopped\"\n"
            "    printf 'attempt\\n' >>\"$XRAY_MITM_TEST_ROOT/tmp/restart-attempts\"\n"
            "    sleep 10\n"
            "    ;;\n"
            "  *) exit 64 ;;\n"
            "esac\n",
            encoding="utf-8",
        )
        app.chmod(0o755)
        self.env["XRAY_MITM_PASSWALL_RESTART_TIMEOUT"] = "1"

        plan = self.plan_all()
        started = time.monotonic()
        _, payload = self.apply(str(plan["token"]), timeout=12)
        elapsed = time.monotonic() - started

        self.assertLess(elapsed, 12)
        self.assertFalse(payload["ok"])
        self.assertEqual(payload["error"], "restore_restart_failed")
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.restart_attempt_count(), 2)
        state = self.root / "etc/xray-mitm/passwall2-routing"
        self.assertTrue((state / "recovery").exists())
        self.assertTrue((state / "backups" / f"{plan['token']}.passwall2").exists())

    def test_fastly_requires_passwall_geodata_at_preview_and_apply(self) -> None:
        self.config.write_text(BASE_CONFIG + "\nconfig global_rules 'rules'\n option v2ray_location_asset '/custom'\n")
        original = self.config.read_bytes()
        custom = self.root / "custom"
        custom.mkdir()
        shutil.copyfile(self.assets / "geosite.dat", custom / "geosite.dat")
        request = self.request_file({"fastly_mitm": True})
        for missing in (True, False):
            if not missing:
                (custom / "geoip.dat").touch()
                (custom / "reject").touch()
            _, blocked = self.helper("plan", str(request), expected_status=69)
            self.assertEqual(blocked["error"], "fastly_geodata_unavailable")
            self.assertNotIn("token", blocked)
            self.assertEqual(self.config.read_bytes(), original)
        (custom / "reject").unlink()
        _, plan = self.helper("plan", str(request))
        (custom / "reject").touch()
        _, failed = self.apply(str(plan["token"]))
        self.assertEqual(failed["error"], "fastly_geodata_unavailable")
        self.assertEqual(self.config.read_bytes(), original)
        self.assertEqual(self.restart_count(), 0)
        self.plan_all()

    def test_fastly_checks_mitm_domain_data_at_preview_and_apply(self) -> None:
        mitm = self.root / "mitm"
        mitm.mkdir()
        (self.root / "etc/config/xray-mitm").write_text(
            "config service 'main'\n option asset_dir '/mitm/'\n"
        )
        site = mitm / "geosite.dat"
        request = self.request_file({"fastly_mitm": True})
        for contents in (None, b"different"):
            if contents is not None:
                site.write_bytes(contents)
            _, blocked = self.helper("plan", str(request), expected_status=69)
            self.assertEqual(blocked["error"], "fastly_geodata_mismatch")
            self.assertNotIn("token", blocked)
            self.assertNotIn("/mitm/", blocked["message"])
        shutil.copyfile(self.assets / "geosite.dat", site)
        _, plan = self.helper("plan", str(request))
        site.write_bytes(b"changed")
        _, failed = self.apply(str(plan["token"]))
        self.assertEqual(failed["error"], "fastly_geodata_mismatch")
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.restart_count(), 0)
        self.plan_all()

    def test_success_without_selected_proxy_restores_previous_routing(self) -> None:
        busybox = self.root / "fake-bin/busybox"
        busybox.write_text(
            '#!/bin/sh\n'
            'case "$1" in\n'
            '  pgrep) test ! -e "$XRAY_MITM_TEST_ROOT/tmp/stopped" || exit 1; printf "123\\n" ;;\n'
            '  netstat)\n'
            '    owner=123/xray\n'
            '    if grep -q xray_mitm_services "$XRAY_MITM_TEST_ROOT/etc/config/passwall2"; then owner=456/xray; fi\n'
            '    printf "tcp 0 0 127.0.0.1:1070 0.0.0.0:* LISTEN %s\\n" "$owner" ;;\n'
            '  *) exit 1 ;;\n'
            'esac\n'
        )
        plan = self.plan_all()
        _, result = self.apply(str(plan["token"]))
        self.assertEqual(result["error"], "service_restart_failed")
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.restart_count(), 2)
        state = self.root / "etc/xray-mitm/passwall2-routing"
        self.assertFalse((state / "recovery").exists())
        self.assertFalse((state / "last-transaction").exists())

    def test_failed_stop_never_credits_the_old_proxy(self) -> None:
        app = self.root / "usr/share/passwall2/app.sh"
        app.write_text(app.read_text().replace('stop) touch', 'stop) exit 1; touch'))
        plan = self.plan_all()
        _, result = self.apply(str(plan["token"]))
        self.assertEqual(result["error"], "restore_restart_failed")
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.restart_count(), 0)
        state = self.root / "etc/xray-mitm/passwall2-routing"
        self.assertTrue((state / "recovery").exists())
        self.assertFalse((state / "last-transaction").exists())

    def test_noop_stop_cannot_confirm_activation(self) -> None:
        app = self.root / "usr/share/passwall2/app.sh"
        app.write_text(app.read_text().replace(
            'stop) touch', 'stop) grep -q xray_mitm_services "$XRAY_MITM_TEST_ROOT/etc/config/passwall2" && exit 0; touch'
        ))
        plan = self.plan_all()
        _, result = self.apply(str(plan["token"]))
        self.assertEqual(result["error"], "service_restart_failed")
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.restart_count(), 1)
        state = self.root / "etc/xray-mitm/passwall2-routing"
        self.assertFalse((state / "recovery").exists())
        self.assertFalse((state / "last-transaction").exists())

    def test_unverifiable_proxy_is_blocked_before_mutation(self) -> None:
        self.uci("set", "passwall2.@global[0].node_socks_port=65536")
        original = self.config.read_bytes()
        plan = self.plan_all()
        _, result = self.apply(str(plan["token"]))
        self.assertEqual(result["error"], "proxy_unverifiable")
        self.assertEqual(self.config.read_bytes(), original)
        self.assertEqual(self.restart_count(), 0)

    def test_disabled_passwall_needs_no_proxy_restart(self) -> None:
        self.uci("set", "passwall2.@global[0].enabled=0")
        (self.root / "tmp/etc/passwall2/var").unlink()
        plan = self.plan_all()
        _, result = self.apply(str(plan["token"]))
        self.assertTrue(result["ok"])
        self.assertEqual(result["service_action"], "none_service_disabled")
        self.assertEqual(self.restart_count(), 0)

    def test_meta_and_fastly_bundles_require_mitm_and_use_one_rule(self) -> None:
        _, plan = self.helper("plan", str(self.request_file({
            "google_mitm": False,
            "google_meet": False,
            "meta_mitm": True,
            "fastly_mitm": True,
        })))
        self.assertTrue(plan["requires_mitm_running"])
        token = str(plan["token"])
        staged_dir = self.root / "tmp/xray-mitm-passwall2-plans" / f"{token}.stage/config"
        domains = self._uci_from_path(staged_dir, "get", "passwall2.xray_mitm_services.domain_list")
        self.assertEqual(domains.splitlines(), [
            "geosite:meta", "geosite:fastly", "geosite:reddit", "geosite:cnn", "domain:buzzfeed.com"
        ])
        self.assertEqual(self._uci_from_path(staged_dir, "get", "passwall2.xray_mitm_services.ip_list"), "geoip:fastly")
        self.assertNotIn("xray_mitm_google", (staged_dir / "passwall2").read_text(encoding="utf-8"))

        _, applied = self.apply(token)
        self.assertTrue(applied["ok"])
        _, inspection = self.helper("inspect")
        self.assertFalse(inspection["routing_state"]["google_mitm"])
        self.assertTrue(inspection["routing_state"]["meta_mitm"])
        self.assertTrue(inspection["routing_state"]["fastly_mitm"])

    def test_google_account_bundle_is_independent_of_gemini(self) -> None:
        _, plan = self.helper("plan", str(self.request_file({
            "gemini": False,
            "android_check": False,
            "youtube_control": False,
            "google_play": False,
            "accounts_google": True,
        })))
        token = str(plan["token"])
        staged_dir = self.root / "tmp/xray-mitm-passwall2-plans" / f"{token}.stage/config"
        self.assertEqual(
            self._uci_from_path(staged_dir, "get", "passwall2.xray_mitm_vpn_overrides.domain_list"),
            "domain:accounts.google.com",
        )

    def test_google_meet_bundle_is_selective_and_uses_mitm_rule(self) -> None:
        _, plan = self.helper("plan", str(self.request_file({
            "gemini": False,
            "android_check": False,
            "youtube_control": False,
            "google_play": False,
            "google_mitm": False,
            "google_meet": True,
            "accounts_google": False,
            "iran_direct": False,
        })))
        token = str(plan["token"])
        staged_dir = self.root / "tmp/xray-mitm-passwall2-plans" / f"{token}.stage/config"
        domains = self._uci_from_path(
            staged_dir, "get", "passwall2.xray_mitm_services.domain_list"
        ).splitlines()
        self.assertEqual(domains, [
            "domain:meet.google.com",
            "domain:meetings.googleapis.com",
            "domain:hangouts.googleapis.com",
            "domain:meetings.clients6.google.com",
            "domain:stream.meet.google.com",
        ])
        self.assertNotIn("geosite:google", domains)

    def test_google_play_bundle_is_independent_of_other_vpn_exceptions(self) -> None:
        _, plan = self.helper("plan", str(self.request_file({
            "gemini": False,
            "android_check": False,
            "youtube_control": False,
            "accounts_google": False,
            "google_play": True,
        })))
        token = str(plan["token"])
        staged_dir = self.root / "tmp/xray-mitm-passwall2-plans" / f"{token}.stage/config"
        domains = self._uci_from_path(
            staged_dir, "get", "passwall2.xray_mitm_vpn_overrides.domain_list"
        ).splitlines()
        self.assertEqual(domains, [
            "domain:play.google.com",
            "domain:play.googleapis.com",
            "domain:play-fe.googleapis.com",
            "domain:android.clients.google.com",
            "domain:android.googleapis.com",
            "domain:checkin.googleapis.com",
            "domain:firebaseinstallations.googleapis.com",
            "domain:oauth2.googleapis.com",
            "domain:mtalk.google.com",
            "domain:dl.google.com",
            "domain:update.googleapis.com",
            "domain:clientservices.googleapis.com",
            "domain:clients4.google.com",
            "domain:optimizationguide-pa.googleapis.com",
            "domain:ssl.gstatic.com",
            "domain:redirector.gvt1.com",
            "domain:play-lh.googleusercontent.com",
            "domain:dns.google",
            "domain:dns.google.com",
        ])
        self.assertNotIn("googlevideo.com", domains)

    def test_second_identical_preview_is_no_change(self) -> None:
        first = self.plan_all()
        _, applied = self.apply(str(first["token"]))
        self.assertTrue(applied["ok"])
        _, second = self.helper("plan", str(self.request_file()))
        self.assertTrue(second["no_change"])
        self.assertEqual(second["operations"], [])

    def test_migrates_old_package_managed_rules_to_three_rules(self) -> None:
        old = BASE_CONFIG.replace(
            "\toption existing_main '_direct'",
            "\toption existing_main '_direct'\n"
            "\toption xray_mitm_gemini 'vpn_node'\n"
            "\toption xray_mitm_android 'vpn_node'\n"
            "\toption xray_mitm_youtube 'vpn_node'\n"
            "\toption xray_mitm_google 'xray_mitm_socks'\n"
            "\toption xray_mitm_ir '_direct'",
        ) + """
config nodes 'xray_mitm_socks'
\toption xray_mitm_managed '1'
\toption remarks 'MITM-DF (localhost)'
\toption type 'Xray'
\toption protocol 'socks'
\toption address '127.0.0.1'
\toption port '10808'

""" + "\n".join(
            f"config shunt_rules '{rule}'\n\toption xray_mitm_managed '1'\n\toption remarks 'old'\n\toption network 'tcp'\n\toption domain_list 'domain:old.invalid'\n\toption group 'main_group'\n"
            for rule in ("xray_mitm_gemini", "xray_mitm_android", "xray_mitm_youtube", "xray_mitm_google", "xray_mitm_ir")
        )
        self.config.write_text(old, encoding="utf-8")
        self.original = self.config.read_bytes()
        plan = self.plan_all()
        token = str(plan["token"])
        staged = self.root / "tmp/xray-mitm-passwall2-plans" / f"{token}.stage/config/passwall2"
        text = staged.read_text(encoding="utf-8")
        for rule in ("xray_mitm_gemini", "xray_mitm_android", "xray_mitm_youtube", "xray_mitm_google", "xray_mitm_ir"):
            self.assertNotIn(f"config shunt_rules '{rule}'", text)
        self.assertIn("config shunt_rules 'xray_mitm_vpn_overrides'", text)
        _, applied = self.apply(token)
        self.assertTrue(applied["ok"])
        _, rolled_back = self.helper("rollback", token)
        self.assertTrue(rolled_back["ok"])
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_reuses_compatible_existing_rules_and_local_mitm_node(self) -> None:
        (self.root / "tmp/etc/passwall2/var").write_text('ACL_acl_default_node="v0iEAVtN"\n')
        busybox = self.root / "fake-bin/busybox"
        busybox.write_text(busybox.read_text().replace("123/xray", "123/sing-box"))
        self.config.write_text(LEGACY_CONFIG, encoding="utf-8")
        self.original = self.config.read_bytes()

        _, inspection = self.helper("inspect")
        self.assertEqual(inspection["rule_sources"]["vpn_overrides"], "existing")
        self.assertEqual(inspection["rule_sources"]["mitm_services"], "existing")
        self.assertEqual(inspection["rule_sources"]["regional_direct"], "existing")
        self.assertEqual(inspection["mitm_node"]["status"], "ready")
        self.assertEqual(inspection["mitm_node"]["source"], "existing")
        self.assertEqual(inspection["mitm_node"]["id"], "sdt8MGIZ")
        self.assertTrue(inspection["routing_state"]["iran_direct"])
        self.assertFalse(inspection["routing_state"]["accounts_google"])
        vpn_ids = [item["id"] for item in inspection["vpn_nodes"]]
        self.assertNotIn("sdt8MGIZ", vpn_ids)
        vpn = next(item for item in inspection["vpn_nodes"] if item["id"] == "2xExBSCp")
        self.assertEqual(base64.b64decode(vpn["remarks_b64"]).decode(), "🇩🇪  𝔻𝔼『🎖』")
        _, rejected = self.helper(
            "plan",
            str(self.request_file({
                "shunt_node": "v0iEAVtN",
                "vpn_node": "sdt8MGIZ",
            })),
            expected_status=65,
        )
        self.assertEqual(rejected["error"], "invalid_vpn_node")

        request = self.request_file({
            "shunt_node": "v0iEAVtN",
            "vpn_node": "2xExBSCp",
            "gemini": True,
            "android_check": False,
            "youtube_control": False,
            "google_mitm": True,
            "iran_direct": True,
            "accounts_google": False,
            "set_default_vpn": False,
        })
        _, plan = self.helper("plan", str(request))
        self.assertFalse(plan["no_change"])
        token = str(plan["token"])
        staged_dir = self.root / "tmp/xray-mitm-passwall2-plans" / f"{token}.stage/config"
        self.assertEqual(self._uci_from_path(staged_dir, "get", "passwall2.v0iEAVtN.xray_mitm_vpn_overrides"), "2xExBSCp")
        self.assertEqual(self._uci_from_path(staged_dir, "get", "passwall2.v0iEAVtN.xray_mitm_services"), "sdt8MGIZ")
        self.assertEqual(self._uci_from_path(staged_dir, "get", "passwall2.v0iEAVtN.xray_mitm_regional_direct"), "_direct")
        self.assertIn("tanya.james-dean.net", self._uci_from_path(staged_dir, "get", "passwall2.IR_Direct.domain_list"))
        staged_text = (staged_dir / "passwall2").read_text(encoding="utf-8")
        self.assertIn("config shunt_rules 'xray_mitm_vpn_overrides'", staged_text)
        self.assertNotIn("option IR_Direct '_direct'", staged_text)
        self.assertEqual(self.config.read_bytes(), self.original)

        _, applied = self.apply(token)
        self.assertTrue(applied["ok"])
        _, after = self.helper("inspect")
        self.assertTrue(after["routing_state"]["gemini"])
        self.assertTrue(after["routing_state"]["google_mitm"])
        self.assertTrue(after["routing_state"]["iran_direct"])
        self.assertFalse(after["routing_state"]["accounts_google"])
        self.assertIn("config shunt_rules 'xray_mitm_vpn_overrides'", self.config.read_text(encoding="utf-8"))
        self.assertEqual(self.restart_count(), 1)

        _, rolled_back = self.helper("rollback", token)
        self.assertTrue(rolled_back["ok"])
        self.assertEqual(self.config.read_bytes(), self.original)

    def test_staging_uses_committable_private_delta_directory(self) -> None:
        helper_text = HELPER.read_text(encoding="utf-8")
        self.assertIn('-t "$STAGE_DELTA_DIR"', helper_text)
        self.assertNotIn('-P "$STAGE_DELTA_DIR"', helper_text)

        broken = self.root / "tmp/broken-passwall2"
        broken.write_text(
            helper_text.replace('-t "$STAGE_DELTA_DIR"', '-P "$STAGE_DELTA_DIR"'),
            encoding="utf-8",
        )
        broken.chmod(0o755)
        request = self.request_file()
        result = subprocess.run(
            ["sh", str(broken), "plan", str(request)],
            env=self.env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["no_change"])
        self.assertEqual(payload["operations"], [])

    def test_plan_recovers_an_interrupted_apply_before_previewing(self) -> None:
        token = "a" * 64
        state = self.root / "etc/xray-mitm/passwall2-routing"
        backup_dir = state / "backups"
        tx_dir = state / "transactions"
        for directory in (self.root / "etc/xray-mitm", state, backup_dir, tx_dir):
            directory.mkdir(mode=0o700, exist_ok=True)
            directory.chmod(0o700)

        backup = backup_dir / f"{token}.passwall2"
        backup.write_bytes(self.original)
        backup.chmod(0o600)
        self.config.write_text(
            BASE_CONFIG.replace("option localhost_proxy '1'", "option localhost_proxy '0'"),
            encoding="utf-8",
        )
        self.config.chmod(0o600)
        interrupted = self.config.read_bytes()
        (tx_dir / f"{token}.meta").write_text(
            "schema=passwall2-uci-v2\n"
            f"pre_hash={hashlib.sha256(self.original).hexdigest()}\n"
            f"post_hash={hashlib.sha256(self.config.read_bytes()).hexdigest()}\n",
            encoding="utf-8",
        )
        (state / "last-transaction").write_text(f"{token}\n", encoding="utf-8")
        marker = state / "recovery"
        marker.write_text(
            "version=2\n"
            "kind=apply\n"
            f"token={token}\n"
            f"restore_hash={hashlib.sha256(self.original).hexdigest()}\n"
            "previous_token=\n",
            encoding="utf-8",
        )
        marker.chmod(0o600)

        _, inspection = self.helper("inspect")
        self.assertTrue(inspection["ok"])
        self.assertTrue(inspection["recovery_pending"])
        self.assertFalse(inspection["writable"])
        self.assertEqual(self.config.read_bytes(), interrupted)
        self.assertEqual(self.restart_count(), 0)
        self.assertTrue(marker.exists())

        _, payload = self.helper("plan", str(self.request_file()))
        self.assertTrue(payload["ok"])
        self.assertEqual(self.config.read_bytes(), self.original)
        self.assertEqual(self.restart_count(), 1)
        self.assertFalse(marker.exists())
        self.assertFalse(backup.exists())
        self.assertFalse((tx_dir / f"{token}.meta").exists())
        self.assertFalse((state / "last-transaction").exists())

    def _uci_from_path(self, config_dir: Path, action: str, reference: str) -> str:
        result = subprocess.run(
            ["uci", "-c", str(config_dir), "-q", action, reference],
            env=self.env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.rstrip("\n")

    def _section_order(self, config_dir: Path) -> list[str]:
        output = self._uci_from_path(config_dir, "show", "passwall2")
        return [line.split("=", 1)[0].split(".", 1)[1] for line in output.splitlines()]


if __name__ == "__main__":
    unittest.main(verbosity=2)
