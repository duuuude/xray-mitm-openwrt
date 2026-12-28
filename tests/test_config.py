#!/usr/bin/env python3
"""Structural tests for the packaged Xray sample configuration."""

from __future__ import annotations

import ipaddress
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SAMPLE = PROJECT / "xray-mitm/files/usr/share/xray-mitm/config.json.example"


def walk(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key, child
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


class PackagedConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = json.loads(SAMPLE.read_text(encoding="utf-8"))
        cls.outbounds = {
            item["tag"]: item
            for item in cls.config["outbounds"]
            if isinstance(item, dict) and isinstance(item.get("tag"), str)
        }
        cls.routing_rules = cls.config["routing"]["rules"]
        cls.routing_tags = {
            rule["outboundTag"]
            for rule in cls.routing_rules
            if isinstance(rule, dict) and isinstance(rule.get("outboundTag"), str)
        }

    def test_runtime_json_contains_no_attribution_or_donation_metadata(self) -> None:
        self.assertNotIn("__Credits__", self.config)
        serialized = SAMPLE.read_text(encoding="utf-8").lower()
        self.assertNotIn("donate", serialized)
        self.assertNotIn("patterniha", serialized)

    def test_unneeded_inherited_policies_are_absent(self) -> None:
        serialized = SAMPLE.read_text(encoding="utf-8")
        self.assertNotIn("geosite:category-ads-all", serialized)
        self.assertNotIn("geosite:khanacademy", serialized)
        self.assertNotIn("tls-repack-frommitm", serialized)

    def test_every_packaged_outbound_is_reachable_from_routing(self) -> None:
        self.assertEqual(set(self.outbounds), self.routing_tags)

    def test_retained_aliases_have_the_expected_consumers(self) -> None:
        hosts = self.config["dns"]["hosts"]
        self.assertEqual(hosts["fastly.redirect"], "github.githubassets.com")
        self.assertEqual(hosts["dns.redirect"], ["1.1.1.1", "1.0.0.1"])

        serialized = SAMPLE.read_text(encoding="utf-8")
        self.assertIn('"redirect": "fastly.redirect:443"', serialized)
        self.assertIn('"redirect": "dns.redirect:443"', serialized)

    def test_managed_google_fallbacks_and_localhost_boundaries_remain(self) -> None:
        self.assertEqual(
            {
                (item["tag"], item["listen"], item["port"])
                for item in self.config["inbounds"]
            },
            {
                ("mixed-in", "127.0.0.1", 10808),
                ("tls-decrypt-h11", "127.0.0.1", 11666),
                ("tls-decrypt-h211", "127.0.0.1", 11777),
            },
        )
        serialized = SAMPLE.read_text(encoding="utf-8")
        self.assertIn('"domain:googlevideo.com"', serialized)
        self.assertIn('"geosite:google"', serialized)
        self.assertIn('"geosite:meta"', serialized)
        self.assertIn('"geosite:fastly"', serialized)

    def test_fastly_ip_rules_use_valid_matching_prefixes(self) -> None:
        self.assertNotIn("geoip:fastly", SAMPLE.read_text(encoding="utf-8"))
        repack = next(rule for rule in self.routing_rules
                      if rule["outboundTag"] == "tls-repack-fastly" and "ip" in rule)
        redirect = next(rule for rule in self.routing_rules
                        if rule["outboundTag"] == "redirect-out-h211" and "ip" in rule)
        self.assertEqual(repack["inboundTag"], ["tls-decrypt-h211"])
        self.assertEqual((redirect["network"], redirect["port"]), ("tcp", 443))
        self.assertEqual(repack["ip"], redirect["ip"])
        networks = [ipaddress.ip_network(value) for value in repack["ip"]]
        self.assertEqual({network.version for network in networks}, {4, 6})
        self.assertTrue(any(ipaddress.ip_address("151.101.1.1") in n for n in networks))
        self.assertFalse(any(ipaddress.ip_address("192.168.1.1") in n for n in networks))

    def test_no_private_key_material_is_embedded(self) -> None:
        for key, value in walk(self.config):
            if key == "keyFile":
                self.assertEqual(value, "/etc/xray-mitm/mycert.key")
            if isinstance(value, str):
                self.assertNotIn("BEGIN ", value)
                self.assertNotIn("0x76a768", value)


class CandidateValidationTests(unittest.TestCase):
    def test_fastly_diagnostic_requires_failed_lookup(self):
        helpers = PROJECT / "xray-mitm/files/usr/libexec/xray-mitm"
        failure = (
            "illegal ip rule: geoip:fastly > common/geodata: "
            "failed to check code FASTLY from geoip.dat > EOF"
        )
        with tempfile.TemporaryDirectory(dir="/tmp") as directory:
            root = Path(directory)
            (root / "usr/bin").mkdir(parents=True)
            (root / "usr/share/v2ray").mkdir(parents=True)
            active = root / "etc/xray-mitm/config.json"
            active.parent.mkdir(parents=True)
            active.write_bytes(SAMPLE.read_bytes())
            uci = root / "usr/bin/uci"
            uci.write_text('#!/bin/sh\necho "$XRAY_MITM_TEST_ROOT/usr/share/v2ray"\n')
            uci.chmod(0o700)
            xray = root / "usr/bin/xray"
            xray.write_text('#!/bin/sh\nprintf "%s\\n" "$DETAIL" >&2\nexit "$RESULT"\n')
            xray.chmod(0o700)
            for mode, detail, code in (
                ("validate", failure, 23),
                ("validate-json", failure, 23),
                ("validate-startup", failure, 23),
                ("validate-startup", "unrelated private detail", 7),
                ("validate", "geoip:fastly: permission denied", 7),
                ("validate", failure, 0),
            ):
                with self.subTest(mode=mode, code=code, detail=detail):
                    result = subprocess.run(
                        ["sh", helpers / "config", mode],
                        env=dict(os.environ, XRAY_MITM_TEST_ROOT=directory,
                                 PATH=f"{uci.parent}:{os.environ['PATH']}",
                                 XRAY_MITM_LIBEXEC=str(helpers), DETAIL=detail, RESULT=str(code)),
                        capture_output=True, text=True)
                    self.assertEqual(result.returncode, 1 if mode == "validate-json" else code)
                    output = result.stdout
                    if mode == "validate-json":
                        payload = json.loads(output)
                        self.assertFalse(payload["ok"])
                        output = payload["output"]
                    if code == 23:
                        self.assertIn("requires a FASTLY entry", output)
                    elif mode == "validate-startup":
                        self.assertEqual(output.strip(), "Xray configuration validation failed")
                        self.assertNotIn(detail, result.stderr)
                    else:
                        self.assertEqual(output.strip(), detail)
                    self.assertEqual(active.read_bytes(), SAMPLE.read_bytes())

    def test_private_json_and_cleanup_on_success_and_rejection(self):
        helpers = PROJECT / "xray-mitm/files/usr/libexec/xray-mitm"
        with tempfile.TemporaryDirectory(dir="/tmp") as directory:
            root = Path(directory)
            slot = root / "etc/xray-mitm/ca/slots/test"
            slot.mkdir(parents=True)
            cert, key = slot / "mycert.crt", slot / "mycert.key"
            cert.write_text("fixture")
            key.write_text("fixture")
            active = root / "etc/xray-mitm/config.json"
            active.write_bytes(SAMPLE.read_bytes())
            (root / "usr/bin").mkdir(parents=True)
            (root / "usr/share/v2ray").mkdir(parents=True)
            uci = root / "usr/bin/uci"
            uci.write_text('#!/bin/sh\necho "$XRAY_MITM_TEST_ROOT/usr/share/v2ray"\n')
            uci.chmod(0o700)
            xray = root / "usr/bin/xray"
            xray.write_text("""#!/bin/sh
set -eu
printf '%s' "$5" > "$XRAY_MITM_TEST_ROOT/seen"
test "${5##*/}" = config.json
test "$(ls -ld "${5%/*}" | cut -c1-10)" = drwx------
test "$(ls -ld "$5" | cut -c1-10)" = -rw-------
grep -Fq "$XRAY_MITM_TEST_ROOT/etc/xray-mitm/ca/slots/test/mycert.crt" "$5"
grep -Fq "$XRAY_MITM_TEST_ROOT/etc/xray-mitm/ca/slots/test/mycert.key" "$5"
exit "$RESULT"
""")
            xray.chmod(0o700)
            for code in (0, 7):
                result = subprocess.run(
                    ["sh", helpers / "config", "validate-with-cert", cert, key],
                    env=dict(os.environ, XRAY_MITM_TEST_ROOT=directory,
                             PATH=f"{uci.parent}:{os.environ['PATH']}",
                             XRAY_MITM_LIBEXEC=str(helpers), RESULT=str(code)),
                    capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertFalse(Path((root / "seen").read_text()).parent.exists())
                self.assertEqual(active.read_bytes(), SAMPLE.read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
