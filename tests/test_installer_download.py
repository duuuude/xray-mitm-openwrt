"""Run the candidate's key verification offline in sh or Git Bash on Windows."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


INSTALLER = Path(__file__).resolve().parents[1] / "install.sh"
KEY = b"-----BEGIN PUBLIC KEY-----\nfixture\n-----END PUBLIC KEY-----\n"
URL = "https://fixtures.invalid/key?test=private"
CURL = "-q -fgsL --proto =https --proto-redir =https --connect-timeout 10 --max-time 30 -o"
WGET = "-q -T 30 -O"


class FeedKeyDownloadTests(unittest.TestCase):
    def simulate(self, tools, expected, error=None):
        """Only fixture tools are on PATH. Stop at the first backup operation."""
        shell = ([str(Path(os.environ["ProgramFiles"]) / "Git/bin/bash.exe"),
                  "--noprofile", "--norc"] if os.name == "nt" else ["/bin/sh"])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "bin").mkdir()
            (root / "tmp").mkdir()
            (root / "install.sh").write_bytes(INSTALLER.read_text(encoding="utf-8").encode())
            (root / "release").write_bytes(
                b'[ "$XRAY_MITM_APK_WORLD" = ./world ] || exit 95\n'
                b'[ "${feed_state_changed:-0}" = 0 ] || exit 96\n'
                b"DISTRIB_RELEASE='25.12.5'\n"
            )
            (root / "calls").touch()

            def stub(name, code):
                path = root / "bin" / name
                path.write_bytes(("#!/bin/sh\nset -eu\n" + code + "\n").encode())
                path.chmod(0o755)

            for name in ("mktemp", "awk", "grep", "sha256sum"):
                stub(name, f'PATH="$SYSTEM_PATH" exec {name} "$@"')
            stub("rm", r"""
[ "$#" = 2 ] || exit 97
case "$1:$2" in
    -f:"$PWD"/tmp/xray-mitm-install.??????/xray-mitm-feed-v1.pem|\
    -rf:"$PWD"/tmp/xray-mitm-install.??????) PATH="$SYSTEM_PATH" exec rm "$@" ;;
    *) echo unsafe-cleanup >> calls; exit 98 ;;
esac
""")
            stub("id", "echo 0")
            stub("apk", "echo apk >> calls; exit 91")
            stub("mkdir", "echo backup >> calls; exit 77")
            for tool, mode in tools.items():
                flags = CURL if tool == "curl" else WGET
                stub(tool, f"""
echo {tool} >> calls
for arg in {flags}; do [ "$1" = "$arg" ] || exit 92; shift; done
[ "$#" -eq 2 ] && [ "$2" = "$XRAY_MITM_PUBLIC_KEY_URL" ] || exit 93
[ ! -e "$1" ] || exit 94
case {mode} in
    ok) printf '%s' '{KEY.decode()}' > "$1" ;;
    latefail) printf '%s' '{KEY.decode()}' > "$1"; exit 4 ;;
    corrupt) printf corrupt > "$1" ;;
    empty) : > "$1" ;;
    *) printf partial > "$1"; echo "$2" >&2; exit {mode} ;;
esac
""")
            # Source the unmodified script in the test shell. Git Bash supplies
            # the ordinary file utilities through /usr/bin, including sha256sum.
            command = ('export SYSTEM_PATH="/usr/bin:/bin:$PATH" TMPDIR="$PWD/tmp"\n'
                       'export PATH="$PWD/bin"\n. ./install.sh')
            # Never inherit rollback flags, shell startup hooks or host feed paths.
            env = {key: os.environ[key] for key in ("PATH", "SystemRoot", "WINDIR", "ComSpec")
                   if key in os.environ}
            result = subprocess.run(
                [*shell, "-c", command], cwd=root, timeout=15, text=True, capture_output=True,
                env=dict(env, XRAY_MITM_OPENWRT_RELEASE_FILE="./release",
                         XRAY_MITM_APK_KEYS_DIR="./keys", XRAY_MITM_APK_WORLD="./world",
                         XRAY_MITM_REPOSITORIES_DIR="./repos", XRAY_MITM_KEEP_DIR="./keep",
                         XRAY_MITM_CONFIG_FILE="./config", XRAY_MITM_STATE_DIR="./state",
                         XRAY_MITM_BACKUP_DIR="./backup", XRAY_MITM_PUBLIC_KEY_URL=URL,
                         XRAY_MITM_PUBLIC_KEY_SHA256=hashlib.sha256(KEY).hexdigest()),
            )
            output = result.stdout + result.stderr
            self.assertEqual((root / "calls").read_text().splitlines(),
                             expected + ([] if error else ["backup"]), output)
            self.assertEqual(list((root / "tmp").iterdir()), [], output)
            self.assertNotIn("test=private", output)
            self.assertEqual(result.returncode, 1 if error else 77, output)
            if error:
                self.assertIn(error, result.stderr)
                self.assertNotIn("Feed key verified", output)
            else:
                self.assertIn("Feed key verified", result.stdout)

    def test_host_rollback_state_and_world_path_are_isolated(self):
        with tempfile.TemporaryDirectory() as outside:
            sentinel = Path(outside) / "world"
            sentinel.write_bytes(b"preserve")
            with patch.dict(os.environ, feed_state_changed="1", XRAY_MITM_APK_WORLD=str(sentinel)):
                self.simulate({}, [], "No supported HTTPS downloader")
            self.assertEqual(sentinel.read_bytes(), b"preserve")

    def test_curl_preferred(self):
        self.simulate({"curl": "ok", "wget": "ok", "uclient-fetch": "ok"}, ["curl"])

    def test_partial_timeout_then_wget(self):
        self.simulate({"curl": 28, "wget": "ok"}, ["curl", "wget"])

    def test_transport_failures_then_stock_fetch(self):
        for code in (5, 6, 7, 16, 18, 52, 55, 56, 92):
            with self.subTest(code=code):
                self.simulate({"curl": code, "uclient-fetch": "ok"}, ["curl", "uclient-fetch"])

    def test_missing_curl(self):
        for tool in ("wget", "uclient-fetch"):
            with self.subTest(tool=tool):
                self.simulate({tool: "ok"}, [tool])

    def test_no_downloader(self):
        self.simulate({}, [], "No supported HTTPS downloader")

    def test_exhausted_downloads(self):
        self.simulate({"curl": 28}, ["curl"], "no fallback")
        self.simulate({"curl": 28, "wget": 4, "uclient-fetch": "ok"},
                      ["curl", "wget"], "wget failed")
        self.simulate({"wget": "latefail"}, ["wget"], "wget failed")

    def test_unverified_bytes_stop_without_retry(self):
        for output in ("corrupt", "empty"):
            with self.subTest(output=output):
                self.simulate({"curl": output, "wget": "ok"}, ["curl"], "SHA-256 mismatch")
        self.simulate({"curl": 28, "wget": "corrupt"}, ["curl", "wget"], "SHA-256 mismatch")

    def test_curl_tls_http_and_local_errors_stop_without_retry(self):
        for code in (60, 35, 22, 23, 1):
            with self.subTest(code=code):
                self.simulate({"curl": code, "wget": "ok"}, ["curl"], f"curl failed (exit {code})")


if __name__ == "__main__":
    unittest.main()
