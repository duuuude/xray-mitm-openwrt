#!/usr/bin/env python3
"""Behavior checks for the signed-feed installer without network or router access."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
import textwrap
import unittest
from pathlib import Path

from check_published_installer import PUBLISHED_SHA256, PUBLISHED_URL
from test_installer_download import FeedKeyDownloadTests  # shared unittest cases


ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "install.sh"
KEY_NAME = "xray-mitm-feed-v1.pem"
OPKG_KEY_DOWNLOAD_NAME = "xray-mitm-feed-v1.usign.pub"
OPKG_KEY_FINGERPRINT = "a" * 16
FEED_URL = "https://fixtures.invalid/feed/25.12/all/packages.adb"
OPKG_FEED_URL = "https://fixtures.invalid/feed/24.10/aarch64_cortex-a53/"


PAIR = ["xray-mitm", "luci-app-xray-mitm"]
PLAN = [["add", "--simulate", *PAIR], ["upgrade", "--simulate", *PAIR]]
MANIFEST = ["--no-network", "list", "--installed", "--manifest", *PAIR]


class InstallerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.bin_dir = self.root / "bin"
        self.fixtures = self.root / "fixtures"
        self.keys_dir = self.root / "etc/apk/keys"
        self.repositories_dir = self.root / "etc/apk/repositories.d"
        self.opkg_keys_dir = self.root / "etc/opkg/keys"
        self.opkg_feeds_file = self.root / "etc/opkg/customfeeds.conf"
        self.opkg_conf_file = self.root / "etc/opkg.conf"
        self.keep_dir = self.root / "lib/upgrade/keep.d"
        self.backup_dir = self.root / "root"
        self.config_file = self.root / "etc/config/xray-mitm"
        self.state_dir = self.root / "etc/xray-mitm"
        self.world_file = self.root / "etc/apk/world"
        for directory in (
            self.bin_dir,
            self.fixtures,
            self.keys_dir,
            self.repositories_dir,
            self.opkg_keys_dir,
            self.keep_dir,
            self.backup_dir,
            self.config_file.parent,
            self.state_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)

        self.apk_log = self.root / "apk.log"
        self.opkg_log = self.root / "opkg.log"
        self.release_file = self.root / "openwrt_release"
        self.release_file.write_text("DISTRIB_RELEASE='25.12.5'\n", encoding="utf-8")
        self.opkg_conf_file.write_text("option check_signature\n", encoding="utf-8")
        self.world_file.write_text("base-files\n", encoding="utf-8")
        self.public_key = self.fixtures / KEY_NAME
        self.public_key.write_text(
            "-----BEGIN PUBLIC KEY-----\n"
            "test-only-public-key-material\n"
            "-----END PUBLIC KEY-----\n",
            encoding="utf-8",
        )
        self.public_key_sha256 = hashlib.sha256(self.public_key.read_bytes()).hexdigest()
        self.opkg_public_key = self.fixtures / OPKG_KEY_DOWNLOAD_NAME
        self.opkg_public_key.write_text(
            "untrusted comment: test-only public key\n"
            "RWRtest-only-public-key-material\n",
            encoding="utf-8",
        )
        self.opkg_public_key_sha256 = hashlib.sha256(
            self.opkg_public_key.read_bytes()
        ).hexdigest()

        self.write_fake(
            "usign",
            """
            import os
            import sys

            if sys.argv[1:2] != ["-F"] or sys.argv[2:3] != ["-p"]:
                raise SystemExit(2)
            print(os.environ["FAKE_USIGN_FINGERPRINT"])
            """,
        )

        self.write_fake(
            "id",
            """
            import os
            print(os.environ.get("FAKE_UID", "0"))
            """,
        )
        key_download = """
            import os
            import shutil
            import sys
            from pathlib import Path

            destination = Path(sys.argv[-2])
            asset = sys.argv[-1].rsplit("/", 1)[-1]
            shutil.copyfile(Path(os.environ["XRAY_MITM_FIXTURES"]) / asset, destination)
        """
        for tool in ("curl", "wget", "uclient-fetch"):
            self.write_fake(tool, key_download)
        self.write_fake("ubus", """
            import json
            import os
            import sys
            from pathlib import Path

            assert sys.argv[1:] == ["call", "service", "list", '{"name":"xray-mitm"}']
            if os.environ.get("FAIL_STATUS"):
                raise SystemExit(1)
            state = Path(os.environ["XRAY_MITM_APK_LOG"]).with_name("service-state")
            print(json.dumps({"xray-mitm": {"instances": {"instance1": {"running": True}}}}
                             if state.exists() else {}))
        """)
        self.write_fake("jsonfilter", """
            import json
            import sys
            obj = json.loads(sys.argv[2])
            if sys.argv[4] == "@":
                print(json.dumps(obj))
            else:
                assert sys.argv[4] == '@["xray-mitm"].instances.*.running'
                print(str(obj["xray-mitm"]["instances"]["instance1"]["running"]).lower())
        """)
        self.write_fake("xray-mitmctl", """
            import os
            import sys
            from pathlib import Path
            assert sys.argv[1:] == ["service", "stop"]
            root = Path(os.environ["XRAY_MITM_APK_LOG"]).parent
            (root / "stop-called").touch()
            if not os.environ.get("IGNORE_STOP"):
                (root / "service-state").unlink()
        """)
        self.write_fake(
            "apk",
            """
            import json
            import os
            import sys
            from pathlib import Path

            assert sys.argv[1] == "--repositories-file"
            repo = Path(sys.argv[2])
            assert repo.stat().st_mode & 0o077 == 0
            indexes = repo.read_text().splitlines()
            assert indexes[0] == os.environ["XRAY_MITM_FEED_URL"]
            with Path(os.environ["XRAY_MITM_APK_LOG"] + ".repos").open("a") as log:
                log.write(json.dumps(indexes) + "\\n")
            args = sys.argv[3:]
            with Path(os.environ["XRAY_MITM_APK_LOG"]).open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(args) + "\\n")

            if args == ["--no-network", "list", "--installed", "--manifest",
                        "xray-mitm", "luci-app-xray-mitm"]:
                sys.stdout.write(os.environ.get("FAKE_MANIFEST", ""))
                if os.environ.get("FAKE_MANIFEST_FAIL"):
                    print("private.invalid/database", file=sys.stderr)
                    raise SystemExit(2)
                raise SystemExit(0)
            if args == ["update"] and os.environ.get("FAKE_APK_UPDATE_FAIL") == "1":
                print(os.environ.get("FAKE_APK_ERROR", ""), file=sys.stderr)
                raise SystemExit(1)
            if len(indexes) > 1 and os.environ.get("FAIL_DEP_INDEX") and args == ["update"]:
                raise SystemExit(1)
            if "--simulate" in args:
                if os.environ.get("UNRESOLVED") or (len(indexes) == 1 and os.environ.get("NEED_DEPS")):
                    raise SystemExit(1)
                raise SystemExit(0)
            if os.environ.get("START_SERVICE") == args[0]:
                Path(os.environ["XRAY_MITM_APK_LOG"]).with_name("service-state").touch()
            if args[0] in ("add", "upgrade") and os.environ.get("FAKE_SIDECAR") == args[0]:
                side = Path(os.environ["XRAY_MITM_CONFIG_FILE"] + ".apk-new")
                if side.exists():
                    side.unlink()
                if os.environ.get("SIDE_DIRECTORY"):
                    side.mkdir()
                elif not os.environ.get("SIDE_DELETE"):
                    side.write_bytes(b"new default")
                    side.chmod(0o644)
            if args[:1] == ["add"] and os.environ.get("FAKE_APK_ADD_FAIL") == "1":
                print("private.invalid/add", file=sys.stderr)
                raise SystemExit(1)
            if args[:1] == ["upgrade"] and os.environ.get("FAKE_APK_UPGRADE_FAIL") == "1":
                print("private.invalid/upgrade")
                raise SystemExit(1)
            if args == ["add", "xray-mitm", "luci-app-xray-mitm"]:
                world = Path(os.environ["XRAY_MITM_APK_WORLD"])
                lines = [
                    line for line in world.read_text(encoding="utf-8").splitlines()
                    if not line.startswith("xray-mitm")
                    and not line.startswith("luci-app-xray-mitm")
                ]
                lines.extend(["xray-mitm", "luci-app-xray-mitm"])
                world.write_text("\\n".join(lines) + "\\n", encoding="utf-8")
            """,
        )
        self.write_fake(
            "opkg",
            """
            import json
            import os
            import sys
            from pathlib import Path

            args = sys.argv[1:]
            with Path(os.environ["XRAY_MITM_OPKG_LOG"]).open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(args) + "\\n")

            if args == ["update"] and os.environ.get("FAKE_OPKG_UPDATE_FAIL") == "1":
                raise SystemExit(1)
            if args[:1] == ["install"] and os.environ.get("FAKE_OPKG_INSTALL_FAIL") == "1":
                Path(os.environ["XRAY_MITM_OPKG_KEYS_DIR"], os.environ["FAKE_USIGN_FINGERPRINT"]).write_text("corrupt key\\n", encoding="utf-8")
                Path(os.environ["XRAY_MITM_OPKG_FEEDS_FILE"]).write_text("corrupt feed\\n", encoding="utf-8")
                Path(os.environ["XRAY_MITM_KEEP_DIR"], "xray-mitm-feed").write_text("corrupt keep\\n", encoding="utf-8")
                raise SystemExit(1)
            if args[:1] == ["upgrade"] and os.environ.get("FAKE_OPKG_UPGRADE_FAIL") == "1":
                Path(os.environ["XRAY_MITM_OPKG_KEYS_DIR"], os.environ["FAKE_USIGN_FINGERPRINT"]).write_text("corrupt key\\n", encoding="utf-8")
                Path(os.environ["XRAY_MITM_OPKG_FEEDS_FILE"]).write_text("corrupt feed\\n", encoding="utf-8")
                Path(os.environ["XRAY_MITM_KEEP_DIR"], "xray-mitm-feed").write_text("corrupt keep\\n", encoding="utf-8")
                raise SystemExit(1)
            """,
        )

    def write_fake(self, name: str, body: str) -> None:
        path = self.bin_dir / name
        path.write_text(
            "#!/usr/bin/env python3\n" + textwrap.dedent(body).lstrip(),
            encoding="utf-8",
        )
        path.chmod(0o755)

    def run_installer(
        self,
        *,
        command: list[str] | None = None,
        fake_uid: str = "0",
        key_sha256: str | None = None,
        extra_env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env.update(
            {
                "FAKE_UID": fake_uid,
                "FAKE_USIGN_FINGERPRINT": OPKG_KEY_FINGERPRINT,
                "PATH": f"{self.bin_dir}:{env['PATH']}",
                "XRAY_MITM_APK_KEYS_DIR": str(self.keys_dir),
                "XRAY_MITM_APK_LOG": str(self.apk_log),
                "XRAY_MITM_APK_WORLD": str(self.world_file),
                "XRAY_MITM_BACKUP_DIR": str(self.backup_dir),
                "XRAY_MITM_CONFIG_FILE": str(self.config_file),
                "XRAY_MITM_FEED_URL": FEED_URL,
                "XRAY_MITM_FIXTURES": str(self.fixtures),
                "XRAY_MITM_KEEP_DIR": str(self.keep_dir),
                "XRAY_MITM_OPENWRT_RELEASE_FILE": str(self.release_file),
                "XRAY_MITM_OPKG_FEED_URL": OPKG_FEED_URL,
                "XRAY_MITM_OPKG_FEEDS_FILE": str(self.opkg_feeds_file),
                "XRAY_MITM_OPKG_KEYS_DIR": str(self.opkg_keys_dir),
                "XRAY_MITM_OPKG_CONF_FILE": str(self.opkg_conf_file),
                "XRAY_MITM_OPKG_LOG": str(self.opkg_log),
                "XRAY_MITM_OPKG_PUBLIC_KEY_SHA256": self.opkg_public_key_sha256,
                "XRAY_MITM_OPKG_PUBLIC_KEY_URL": f"https://fixtures.invalid/{OPKG_KEY_DOWNLOAD_NAME}",
                "XRAY_MITM_PUBLIC_KEY_SHA256": key_sha256 or self.public_key_sha256,
                "XRAY_MITM_PUBLIC_KEY_URL": f"https://fixtures.invalid/{KEY_NAME}",
                "XRAY_MITM_REPOSITORIES_DIR": str(self.repositories_dir),
                "XRAY_MITM_STATE_DIR": str(self.state_dir),
            }
        )
        if extra_env:
            env.update(extra_env)
        return subprocess.run(
            command or ["sh", str(INSTALLER)],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            check=False,
        )

    def apk_calls(self) -> list[list[str]]:
        if not self.apk_log.exists():
            return []
        return [json.loads(line) for line in self.apk_log.read_text().splitlines()]

    def opkg_calls(self) -> list[list[str]]:
        if not self.opkg_log.exists():
            return []
        return [json.loads(line) for line in self.opkg_log.read_text().splitlines()]

    @property
    def installed_key(self) -> Path:
        return self.keys_dir / KEY_NAME

    @property
    def installed_opkg_key(self) -> Path:
        return self.opkg_keys_dir / OPKG_KEY_FINGERPRINT

    @property
    def repository_file(self) -> Path:
        return self.repositories_dir / "xray-mitm.list"

    @property
    def keep_file(self) -> Path:
        return self.keep_dir / "xray-mitm-feed"

    def test_partial_key_timeout_recovers_before_apk_install(self) -> None:
        self.write_fake("curl", """
            import sys
            from pathlib import Path
            Path(sys.argv[-2]).write_bytes(b"partial")
            raise SystemExit(28)
        """)
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Authenticated installation/update complete.", result.stdout)
        self.assertEqual(self.installed_key.read_bytes(), self.public_key.read_bytes())
        self.assertEqual(self.apk_calls(), [["update"], *PLAN, ["add", *PAIR], ["upgrade", *PAIR]])

    def test_verified_key_configures_feed_and_installs_by_package_name(self) -> None:
        result = self.run_installer()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Authenticated installation/update complete.", result.stdout)
        self.assertIn("Package manager: apk", result.stdout)
        self.assertIn(self.public_key_sha256, result.stdout)
        self.assertEqual(
            self.apk_calls(),
            [
                ["update"],
                *PLAN,
                ["add", "xray-mitm", "luci-app-xray-mitm"],
                ["upgrade", "xray-mitm", "luci-app-xray-mitm"],
            ],
        )
        self.assertEqual(self.installed_key.read_bytes(), self.public_key.read_bytes())
        self.assertEqual(self.repository_file.read_text(), FEED_URL + "\n")
        self.assertEqual(
            self.keep_file.read_text(),
            f"{self.installed_key}\n{self.repository_file}\n",
        )
        self.assertNotIn("--allow-untrusted", json.dumps(self.apk_calls()))
        self.assertIn("xray-mitm\n", self.world_file.read_text())
        self.assertIn("luci-app-xray-mitm\n", self.world_file.read_text())
        self.assertIn("Basic -> Setup", result.stdout)
        self.assertIn("Set up automatically", result.stdout)
        self.assertIn("Basic -> Routing", result.stdout)
        self.assertNotIn("install the packaged default configuration", result.stdout)

    def test_inherited_rollback_flag_cannot_remove_files_before_snapshot(self) -> None:
        paths = (self.installed_key, self.repository_file, self.keep_file, self.world_file)
        for path in paths:
            path.write_bytes(b"original")
        result = self.run_installer(key_sha256="0" * 64, extra_env={"feed_state_changed": "1"})
        self.assertEqual(result.returncode, 1)
        self.assertIn("SHA-256 mismatch", result.stderr)
        self.assertEqual(self.apk_calls(), [])
        for path in paths:
            self.assertTrue(path.is_file(), path.name)
            self.assertEqual(path.read_bytes(), b"original")

    def test_fingerprint_mismatch_stops_before_system_changes(self) -> None:
        result = self.run_installer(key_sha256="0" * 64)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("SHA-256 mismatch", result.stderr)
        self.assertEqual(self.apk_calls(), [])
        self.assertFalse(self.installed_key.exists())
        self.assertFalse(self.repository_file.exists())
        self.assertEqual(self.world_file.read_text(), "base-files\n")

    def test_24_10_uses_opkg_and_preserves_unrelated_feed_entries(self) -> None:
        self.release_file.write_text("DISTRIB_RELEASE='24.10.8'\n", encoding="utf-8")
        self.opkg_feeds_file.write_text(
            "src/gz openwrt_core https://downloads.openwrt.org/core\n"
            "src/gz xray_mitm https://old.invalid/xray\n",
            encoding="utf-8",
        )

        result = self.run_installer()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Package manager: opkg", result.stdout)
        self.assertEqual(
            self.opkg_calls(),
            [
                ["update"],
                ["install", "xray-mitm", "luci-app-xray-mitm"],
                ["upgrade", "xray-mitm", "luci-app-xray-mitm"],
            ],
        )
        self.assertEqual(
            self.installed_opkg_key.read_bytes(), self.opkg_public_key.read_bytes()
        )
        self.assertEqual(
            self.opkg_feeds_file.read_text(),
            "src/gz openwrt_core https://downloads.openwrt.org/core\n"
            f"src/gz xray_mitm {OPKG_FEED_URL}\n",
        )
        self.assertEqual(
            self.keep_file.read_text(),
            f"{self.installed_opkg_key}\n{self.opkg_feeds_file}\n",
        )
        self.assertEqual(self.world_file.read_text(), "base-files\n")
        self.assertIn("no unsigned or forced dependency install", result.stdout)
        self.assertNotIn(OPKG_FEED_URL, result.stdout)

    def test_24_10_requires_explicit_feed_inputs_before_changes(self) -> None:
        self.release_file.write_text("DISTRIB_RELEASE='24.10.8'\n", encoding="utf-8")

        result = self.run_installer(extra_env={"XRAY_MITM_OPKG_FEED_URL": ""})

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no public 24.10 feed is configured", result.stderr)
        self.assertEqual(self.opkg_calls(), [])
        self.assertFalse(self.installed_opkg_key.exists())
        self.assertFalse(self.opkg_feeds_file.exists())

    def test_24_10_creates_owned_feed_entry_when_custom_feeds_are_absent(self) -> None:
        self.release_file.write_text("DISTRIB_RELEASE='24.10.8'\n", encoding="utf-8")

        result = self.run_installer()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            self.opkg_feeds_file.read_text(),
            f"src/gz xray_mitm {OPKG_FEED_URL}\n",
        )

    def test_24_10_refuses_when_opkg_signature_check_is_disabled(self) -> None:
        self.release_file.write_text("DISTRIB_RELEASE='24.10.8'\n", encoding="utf-8")
        self.opkg_conf_file.write_text("# option check_signature\n", encoding="utf-8")

        result = self.run_installer()

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("signature checking is not enabled", result.stderr)
        self.assertEqual(self.opkg_calls(), [])
        self.assertFalse(self.installed_opkg_key.exists())
        self.assertFalse(self.opkg_feeds_file.exists())

    def test_24_10_update_failure_restores_previous_feed_state(self) -> None:
        self.release_file.write_text("DISTRIB_RELEASE='24.10.8'\n", encoding="utf-8")
        self.installed_opkg_key.write_text("old usign key\n", encoding="utf-8")
        previous_feed = "src/gz openwrt_core https://downloads.openwrt.org/core\n"
        self.opkg_feeds_file.write_text(previous_feed, encoding="utf-8")
        self.keep_file.write_text("old keep\n", encoding="utf-8")

        result = self.run_installer(extra_env={"FAKE_OPKG_UPDATE_FAIL": "1"})

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("previous feed state was restored", result.stderr)
        self.assertEqual(self.opkg_calls(), [["update"]])
        self.assertEqual(self.installed_opkg_key.read_text(), "old usign key\n")
        self.assertEqual(self.opkg_feeds_file.read_text(), previous_feed)
        self.assertEqual(self.keep_file.read_text(), "old keep\n")

    def test_24_10_install_failure_restores_previous_feed_state(self) -> None:
        self.release_file.write_text("DISTRIB_RELEASE='24.10.8'\n", encoding="utf-8")
        self.installed_opkg_key.write_text("old usign key\n", encoding="utf-8")
        previous_feed = "src/gz openwrt_core https://downloads.openwrt.org/core\n"
        self.opkg_feeds_file.write_text(previous_feed, encoding="utf-8")
        self.keep_file.write_text("old keep\n", encoding="utf-8")

        result = self.run_installer(extra_env={"FAKE_OPKG_INSTALL_FAIL": "1"})

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("previous feed state was restored", result.stderr)
        self.assertEqual(
            self.opkg_calls(), [["update"], ["install", "xray-mitm", "luci-app-xray-mitm"]]
        )
        self.assertEqual(self.installed_opkg_key.read_text(), "old usign key\n")
        self.assertEqual(self.opkg_feeds_file.read_text(), previous_feed)
        self.assertEqual(self.keep_file.read_text(), "old keep\n")

    def test_24_10_upgrade_failure_restores_previous_feed_state(self) -> None:
        self.release_file.write_text("DISTRIB_RELEASE='24.10.8'\n", encoding="utf-8")
        self.installed_opkg_key.write_text("old usign key\n", encoding="utf-8")
        previous_feed = "src/gz openwrt_core https://downloads.openwrt.org/core\n"
        self.opkg_feeds_file.write_text(previous_feed, encoding="utf-8")
        self.keep_file.write_text("old keep\n", encoding="utf-8")

        result = self.run_installer(extra_env={"FAKE_OPKG_UPGRADE_FAIL": "1"})

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("previous feed state was restored", result.stderr)
        self.assertEqual(
            self.opkg_calls(),
            [
                ["update"],
                ["install", "xray-mitm", "luci-app-xray-mitm"],
                ["upgrade", "xray-mitm", "luci-app-xray-mitm"],
            ],
        )
        self.assertEqual(self.installed_opkg_key.read_text(), "old usign key\n")
        self.assertEqual(self.opkg_feeds_file.read_text(), previous_feed)
        self.assertEqual(self.keep_file.read_text(), "old keep\n")

    def test_24_10_rejects_credential_or_control_character_urls(self) -> None:
        self.release_file.write_text("DISTRIB_RELEASE='24.10.8'\n", encoding="utf-8")
        cases = {
            "XRAY_MITM_OPKG_PUBLIC_KEY_URL": "https://user:secret@fixtures.invalid/key",
            "XRAY_MITM_OPKG_FEED_URL": "https://fixtures.invalid/feed/24.10/" + chr(10) + "malicious",
        }

        for variable, value in cases.items():
            with self.subTest(variable=variable):
                result = self.run_installer(extra_env={variable: value})

                self.assertNotEqual(result.returncode, 0)
                self.assertTrue(
                    "no credentials" in result.stderr
                    or "whitespace or control characters" in result.stderr,
                    result.stderr,
                )
                self.assertNotIn("secret", result.stdout + result.stderr)
                self.assertEqual(self.opkg_calls(), [])
                self.assertFalse(self.installed_opkg_key.exists())
                self.assertFalse(self.opkg_feeds_file.exists())
                if self.apk_log.exists():
                    self.apk_log.unlink()
                if self.opkg_log.exists():
                    self.opkg_log.unlink()

    def test_24_10_rejects_invalid_usign_fingerprint(self) -> None:
        self.release_file.write_text("DISTRIB_RELEASE='24.10.8'\n", encoding="utf-8")

        result = self.run_installer(
            extra_env={"FAKE_USIGN_FINGERPRINT": "a" * 64}
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid usign fingerprint", result.stderr)
        self.assertEqual(self.opkg_calls(), [])
        self.assertFalse(self.installed_opkg_key.exists())
        self.assertFalse(self.opkg_feeds_file.exists())

    def test_private_key_marker_is_rejected(self) -> None:
        self.public_key.write_text(
            "-----BEGIN PUBLIC KEY-----\n"
            "-----BEGIN PRIVATE KEY-----\n"
            "-----END PRIVATE KEY-----\n",
            encoding="utf-8",
        )
        digest = hashlib.sha256(self.public_key.read_bytes()).hexdigest()

        result = self.run_installer(key_sha256=digest)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("private-key material", result.stderr)
        self.assertEqual(self.apk_calls(), [])

    def bootstrap(self, shell="sh", windows=False, failure=""):
        # Bind only fixture tools. Never let a test contact an SSH host or URL.
        lines = [line for line in (ROOT / "README.md").read_text().splitlines()
                 if line.startswith(("ssh ", "ssh.exe ", "(d=$(mktemp"))]
        self.assertEqual(len(lines), 3)
        for line in lines:
            self.assertIn(line + "\n", (ROOT / "README.fa.md").read_text())
        # Exercise the same command against the unpublished candidate bytes.
        # The public release URL and pin are tested independently in CI.
        for line in lines:
            self.assertIn(" = x" + PUBLISHED_SHA256 + " ||", line)
        candidate_pin = hashlib.sha256(INSTALLER.read_bytes()).hexdigest()
        lines = [line.replace(PUBLISHED_SHA256, candidate_pin) for line in lines]
        remote = lines[2]
        self.assertNotRegex(remote, r"""['"\\]""")
        self.assertEqual(lines[0], f"ssh root@192.168.1.1 '{remote}'")
        self.assertEqual(lines[1], f"ssh.exe root@192.168.1.1 '{remote}'")
        for name in ("ssh", "ssh.exe"):
            self.write_fake(name, """
                import os, sys
                assert sys.argv[1:] == ["root@192.168.1.1", os.environ["EXPECTED_REMOTE"]]
                os.execv("/bin/sh", ["sh", "-c", sys.argv[2]])
            """)
        log = self.root / "downloads"
        log.write_text("")
        downloader = """
            import os, sys, shutil
            from pathlib import Path
            tool = Path(sys.argv[0]).name
            if sys.argv[-1] != os.environ["PUBLISHED_URL"]:
                # Route inner feed-key requests to the separate fixture.
                fixture = Path(sys.argv[0]).with_name("uclient-fetch")
                os.execv(fixture, [str(fixture), *sys.argv[1:]])
            failure = os.environ["FAILURE"]
            with open(os.environ["DOWNLOAD_LOG"], "a") as calls:
                print(tool, file=calls)
            target = Path("install.sh")
            url = os.environ["PUBLISHED_URL"]
            if tool == "curl":
                assert sys.argv[1:] == ["-q", "-fsSL", "--proto", "=https",
                                        "--proto-redir", "=https", "--max-time",
                                        "90", "-o", "install.sh", url]
                if failure == "no_curl":
                    raise SystemExit(127)
                if failure in ("timeout", "download", "bad_wget", "no_wget"):
                    target.write_text("touch $MARKER")
                    raise SystemExit(28)
            else:
                assert sys.argv[1:] == ["-T", "30", "-O", "install.sh", url]
                assert not target.exists()
                if failure == "no_wget":
                    raise SystemExit(127)
                if failure == "download":
                    shutil.copyfile(os.environ["SCRIPT"], target)
                    raise SystemExit(4)
            if failure in ("corrupt", "bad_wget"):
                target.write_text("touch $MARKER")
            else:
                shutil.copyfile(os.environ["SCRIPT"], target)
        """
        for tool in ("wget", "curl"):
            self.write_fake(tool, downloader)
        env = {"DOWNLOAD_LOG": str(log), "PUBLISHED_URL": PUBLISHED_URL, "SCRIPT": str(INSTALLER), "EXPECTED_REMOTE": remote, "FAILURE": failure,
               "MARKER": str(self.root / "executed")}
        if failure == "installer":
            env["FAKE_UID"] = "1"
        result = self.run_installer(command=[shell, "-c", lines[int(windows)]], extra_env=env)
        expected = ["curl"]
        if failure in ("timeout", "download", "bad_wget", "no_curl", "no_wget"):
            expected.append("wget")
        self.assertEqual(log.read_text().splitlines(), expected, result.stderr)
        return result

    def test_readme_wget_after_curl_timeout(self):
        for shell in ("sh", "bash", "zsh", "dash"):
            if shutil.which(shell):
                with self.subTest(shell=shell):
                    result = self.bootstrap(shell, failure="timeout")
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("Authenticated installation/update complete.", result.stdout)
                    self.assertFalse((self.root / "executed").exists())

    def test_readme_wget_when_curl_unavailable(self):
        result = self.bootstrap(failure="no_curl")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Authenticated installation/update complete.", result.stdout)

    def test_readme_bootstrap_posix_shells(self):
        for shell in ("sh", "bash", "zsh", "dash"):
            if shutil.which(shell):
                with self.subTest(shell=shell):
                    result = self.bootstrap(shell)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("Authenticated installation/update complete.", result.stdout)

    def test_powershell_literal_remote_payload(self):
        # This tests the single-quoted payload, not Windows argument passing.
        result = self.bootstrap(windows=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_readme_bootstrap_fails_closed(self):
        for failure, message in (("download", ""), ("no_wget", ""),
                                 ("bad_wget", "checksum mismatch"), ("corrupt", "checksum mismatch"),
                                 ("installer", "Run this installer as root")):
            with self.subTest(failure=failure):
                result = self.bootstrap(failure=failure)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertFalse((self.root / "executed").exists())
                self.assertEqual(self.apk_calls(), [])

    def official_feeds(self):
        self.release_file.write_text("DISTRIB_RELEASE=25.12.5\nDISTRIB_ARCH=aarch64_cortex-a53\n")
        prefix = "https://downloads.openwrt.org/releases/25.12.5/packages/aarch64_cortex-a53/"
        feeds = [prefix + name + "/packages.adb" for name in ("base", "packages", "luci")]
        entries = feeds + [feeds[0], prefix + "routing/packages.adb",
                           "https://broken.invalid/packages.adb",
                           prefix.replace("25.12.5", "25.12.4") + "base/packages.adb",
                           prefix.replace("aarch64_cortex-a53", "arm") + "luci/packages.adb",
                           "https://downloads.openwrt.org/releases/25.12.5/targets/mediatek/filogic/kmods/x/packages.adb"]
        (self.repositories_dir / "distfeeds.list").write_text("\n".join(entries) + "\n")
        return feeds

    def scopes(self):
        return [json.loads(line) for line in Path(str(self.apk_log) + ".repos").read_text().splitlines()]

    def test_broken_unrelated_indexes_never_used(self):
        self.official_feeds()
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.scopes(), [[FEED_URL]] * 5)

    def test_dependency_fallback_matches_only_active_release_and_cpu(self):
        feeds = self.official_feeds()
        result = self.run_installer(extra_env={"NEED_DEPS": "1"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.scopes(), [[FEED_URL]] * 2 + [[FEED_URL, *feeds]] * 5)
        self.assertEqual(self.repository_file.read_text(), FEED_URL + "\n")

    def test_disabled_dependency_indexes_stay_disabled(self):
        feeds = self.official_feeds()
        (self.repositories_dir / "distfeeds.list").write_text("# " + feeds[0] + "\n")
        result = self.run_installer(extra_env={"NEED_DEPS": "1"})
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.apk_calls(), [["update"], PLAN[0], MANIFEST])
        self.assertFalse(self.installed_key.exists())

    def test_dependency_failure_stops_before_mutation(self):
        self.official_feeds()
        result = self.run_installer(extra_env={"NEED_DEPS": "1", "FAIL_DEP_INDEX": "1"})
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.apk_calls(), [["update"], PLAN[0], ["update"], MANIFEST])
        self.assertFalse(self.repository_file.exists())
        self.assertEqual(self.world_file.read_text(), "base-files\n")

    def test_unresolved_simulation_stops_before_install(self):
        self.official_feeds()
        result = self.run_installer(extra_env={"UNRESOLVED": "1"})
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.apk_calls(), [["update"], PLAN[0]] * 2 + [MANIFEST])
        self.assertFalse(self.installed_key.exists())

    def test_apk_update_reports_only_supported_failure_categories(self) -> None:
        cases = (
            ("wget: timed out fetching private.invalid/key", "network transport"),
            ("UNTRUSTED signature at private.invalid/feed", "trust verification"),
            ("unsatisfiable constraints: secret-package", "dependency resolution"),
            ("opaque private.invalid failure", "cause could not be determined"),
        )
        for raw, expected in cases:
            with self.subTest(expected=expected):
                result = self.run_installer(extra_env={
                    "FAKE_APK_UPDATE_FAIL": "1", "FAKE_APK_ERROR": raw,
                })
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("project index refresh", result.stderr)
                self.assertIn(expected, result.stderr)
                self.assertNotIn("private.invalid", result.stderr)
                self.assertFalse(self.installed_key.exists())
                self.assertFalse(self.repository_file.exists())
                self.assertFalse(self.keep_file.exists())

    def test_apk_update_failure_restores_previous_feed_and_world(self) -> None:
        self.installed_key.write_text("old key\n", encoding="utf-8")
        self.repository_file.write_text("https://old.invalid/packages.adb\n", encoding="utf-8")
        self.keep_file.write_text("old keep\n", encoding="utf-8")
        self.world_file.write_text("base-files\nxray-mitm=0.1.0-r4\n", encoding="utf-8")

        result = self.run_installer(extra_env={"FAKE_APK_UPDATE_FAIL": "1"})

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("previous feed state was restored", result.stderr)
        self.assertEqual(self.apk_calls(), [["update"], MANIFEST])
        self.assertEqual(self.installed_key.read_text(), "old key\n")
        self.assertEqual(
            self.repository_file.read_text(), "https://old.invalid/packages.adb\n"
        )
        self.assertEqual(self.keep_file.read_text(), "old keep\n")
        self.assertEqual(self.world_file.read_text(), "base-files\nxray-mitm=0.1.0-r4\n")

    def test_apk_add_failure_restores_previous_feed_and_world(self) -> None:
        previous_world = "base-files\nxray-mitm=0.1.0-r4\n"
        self.world_file.write_text(previous_world, encoding="utf-8")

        result = self.run_installer(extra_env={"FAKE_APK_ADD_FAIL": "1"})

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("previous feed and package-selection state was restored", result.stderr)
        self.assertNotIn("private.invalid", result.stdout + result.stderr)
        self.assertEqual(
            self.apk_calls(),
            [["update"], *PLAN, ["add", "xray-mitm", "luci-app-xray-mitm"], MANIFEST],
        )
        self.assertFalse(self.installed_key.exists())
        self.assertFalse(self.repository_file.exists())
        self.assertFalse(self.keep_file.exists())
        self.assertEqual(self.world_file.read_text(), previous_world)

    def test_targeted_upgrade_failure_restores_previous_feed_and_world(self) -> None:
        previous_world = "base-files\nxray-mitm=0.1.0-r4\n"
        self.world_file.write_text(previous_world, encoding="utf-8")

        result = self.run_installer(extra_env={"FAKE_APK_UPGRADE_FAIL": "1"})

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Package upgrade failed", result.stderr)
        self.assertNotIn("private.invalid", result.stdout + result.stderr)
        self.assertEqual(
            self.apk_calls(),
            [
                ["update"],
                *PLAN,
                ["add", "xray-mitm", "luci-app-xray-mitm"],
                ["upgrade", "xray-mitm", "luci-app-xray-mitm"],
                MANIFEST,
            ],
        )
        self.assertFalse(self.installed_key.exists())
        self.assertFalse(self.repository_file.exists())
        self.assertFalse(self.keep_file.exists())
        self.assertEqual(self.world_file.read_text(), previous_world)

    def test_restore_stopped_service_after_package_hooks(self):
        for phase, fail in (("add", True), ("upgrade", True), ("upgrade", False)):
            with self.subTest(phase=phase, fail=fail):
                stop = self.root / "stop-called"
                stop.unlink(missing_ok=True)
                result = self.run_installer(extra_env={
                    "START_SERVICE": phase, f"FAKE_APK_{phase.upper()}_FAIL": str(int(fail)),
                })
                self.assertEqual(result.returncode, int(fail), result.stderr)
                self.assertTrue(stop.exists())
                self.assertFalse((self.root / "service-state").exists())

    def test_running_service_is_not_stopped(self):
        (self.root / "service-state").touch()
        result = self.run_installer()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "stop-called").exists())

    def test_unknown_service_state_blocks_writes(self):
        result = self.run_installer(extra_env={"FAIL_STATUS": "1"})
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn(["add", *PAIR], self.apk_calls())
        self.assertFalse((self.root / "stop-called").exists())

    def test_unconfirmed_stop_blocks_success(self):
        result = self.run_installer(extra_env={"START_SERVICE": "upgrade", "IGNORE_STOP": "1"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot confirm xray-mitm is stopped", result.stderr)
        self.assertNotIn("installation/update complete", result.stdout)

    def test_apk_failure_reports_installed_pair_from_one_offline_query(self):
        cases = (
            (
                "luci-app-xray-mitm 26.358.43721~716a912\nxray-mitm 0.4.10-r1\n",
                "0.4.10-r1", "26.358.43721~716a912",
            ),
            ("xray-mitm 0.4.9-r1\n", "0.4.9-r1", "not installed"),
            ("luci-app-xray-mitm 26.360.56243~ba1c691\n", "not installed", "26.360.56243~ba1c691"),
            ("", "not installed", "not installed"),
        )
        for manifest, core, luci in cases:
            with self.subTest(core=core, luci=luci):
                result = self.run_installer(extra_env={
                    "FAKE_APK_UPGRADE_FAIL": "1", "FAKE_MANIFEST": manifest,
                })
                self.assertEqual(result.returncode, 1)
                self.assertIn("previous feed and package-selection state was restored", result.stderr)
                self.assertIn(
                    f"Installed versions: xray-mitm={core}, luci-app-xray-mitm={luci}.",
                    result.stderr,
                )
                self.assertEqual(result.stderr.count("Installed versions:"), 1)
                self.assertEqual(self.apk_calls()[-1], MANIFEST)

    def test_apk_unreadable_or_malformed_manifest_never_leaks_raw_output(self):
        cases = (
            {"FAKE_MANIFEST_FAIL": "1", "FAKE_MANIFEST": "xray-mitm 0.4.10-r1\n"},
            {"FAKE_MANIFEST": "xray-mitm 0.4.10-r1\nxray-mitm 0.4.9-r1\n"},
            {"FAKE_MANIFEST": "xray-mitm 0.4.10-r1 private.invalid\n"},
            {"FAKE_MANIFEST": "other 0.4.10-r1\n"},
            {"FAKE_MANIFEST": "xray-mitm 0.4.10-r1\x1b[31m\n"},
            {"FAKE_MANIFEST": "xray-mitm " + "1" * 129 + "\n"},
        )
        for env in cases:
            with self.subTest(env=env):
                result = self.run_installer(extra_env={"FAKE_APK_ADD_FAIL": "1", **env})
                self.assertEqual(result.returncode, 1)
                self.assertIn("Package installation failed", result.stderr)
                self.assertIn(
                    "Installed versions: xray-mitm=unknown, luci-app-xray-mitm=unknown",
                    result.stderr,
                )
                self.assertNotIn("private.invalid", result.stdout + result.stderr)
                self.assertNotIn("0.4.10-r1", result.stdout + result.stderr)
                self.assertNotIn("\x1b", result.stderr)

    def test_apk_preserves_pending_config_on_success_and_failure(self):
        side = self.config_file.with_suffix(".apk-new")
        original = b"private pending bytes\x00"
        side.write_bytes(original)
        side.chmod(0o600)
        for action in ("add", "upgrade"):
            for fail in (False, True):
                with self.subTest(action=action, fail=fail):
                    result = self.run_installer(extra_env={
                        "FAKE_SIDECAR": action,
                        f"FAKE_APK_{action.upper()}_FAIL": str(int(fail)),
                        "SIDE_DELETE": "1" if fail else "",
                    })
                    self.assertEqual(result.returncode == 0, not fail, result.stderr)
                    self.assertNotIn("private pending", result.stdout + result.stderr)
                    self.assertEqual(side.read_bytes(), original)
                    self.assertEqual(side.stat().st_mode & 0o777, 0o600)
                    for backup in self.backup_dir.glob("*.tar.gz"):
                        with tarfile.open(backup) as archive:
                            self.assertEqual(archive.extractfile(str(side).lstrip("/")).read(), original)
                    self.assertTrue(list(self.backup_dir.glob("*.tar.gz")))

    def test_term_during_sidecar_restore_finishes_recovery(self):
        side = self.config_file.with_suffix(".apk-new")
        self.write_fake("cmp", """
            import os, signal, sys
            from pathlib import Path
            dst = Path(sys.argv[-1])
            marker = Path(os.environ["TERM_MARKER"])
            if dst.name.startswith("xray-mitm.apk-new.") and not marker.exists():
                marker.touch()
                os.kill(os.getppid(), signal.SIGTERM)
                sys.exit(1)
            os.execv(os.environ["REAL_CMP"], sys.argv)
        """)
        side.write_bytes(b"pending")
        side.chmod(0o600)
        result = self.run_installer(extra_env={
            "REAL_CMP": shutil.which("cmp"),
            "TERM_MARKER": str(self.root / "sent"),
            "FAKE_SIDECAR": "upgrade",
        })
        self.assertEqual(result.returncode, 143, result.stderr)
        self.assertIn("Installed versions:", result.stderr)
        self.assertEqual(side.read_bytes(), b"pending")
        self.assertEqual(side.stat().st_mode & 0o777, 0o600)
        self.assertFalse(list(side.parent.glob("xray-mitm.apk-new.*")))

    def test_apk_keeps_first_pending_config(self):
        result = self.run_installer(extra_env={"FAKE_SIDECAR": "add"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.config_file.with_suffix(".apk-new").read_bytes(), b"new default")

    def test_apk_refuses_dangling_pending_link_before_changes(self):
        self.config_file.with_suffix(".apk-new").symlink_to(self.root / "missing")
        result = self.run_installer()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.apk_calls(), [])

    def test_apk_restore_failure_blocks_success_and_retains_backup(self):
        self.config_file.with_suffix(".apk-new").write_bytes(b"pending")
        result = self.run_installer(extra_env={"FAKE_SIDECAR": "upgrade", "SIDE_DIRECTORY": "1"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Cannot restore .apk-new", result.stderr)
        self.assertNotIn("installation/update complete", result.stdout)
        self.assertTrue(list(self.backup_dir.glob("*.tar.gz")))

    def test_backup_is_private_and_contains_existing_state(self) -> None:
        self.config_file.write_text("config service 'main'\n", encoding="utf-8")
        (self.state_dir / "config.json").write_text("{}\n", encoding="utf-8")

        result = self.run_installer()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        backups = list(self.backup_dir.glob("xray-mitm-before-install-*.tar.gz"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].stat().st_mode & 0o777, 0o600)
        listing = subprocess.check_output(["tar", "-tzf", str(backups[0])], text=True)
        self.assertIn("xray-mitm", listing)
        self.assertIn("world", listing)

    def test_backup_retention_keeps_latest_three_project_backups(self) -> None:
        old_backups = [
            "xray-mitm-before-install-20200101-000000.tar.gz",
            "xray-mitm-before-install-20200102-000000.tar.gz",
            "xray-mitm-before-install-20200103-000000.tar.gz",
            "xray-mitm-before-install-20200104-000000.tar.gz",
        ]
        for name in old_backups:
            path = self.backup_dir / name
            path.write_bytes(b"old backup")
            path.chmod(0o644)
        unrelated = self.backup_dir / "xray-mitm-other.tar.gz"
        unrelated.write_bytes(b"keep this file")

        result = self.run_installer()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        backups = sorted(self.backup_dir.glob("xray-mitm-before-install-*.tar.gz"))
        self.assertEqual(len(backups), 3)
        self.assertFalse((self.backup_dir / old_backups[0]).exists())
        self.assertFalse((self.backup_dir / old_backups[1]).exists())
        self.assertTrue((self.backup_dir / old_backups[2]).exists())
        self.assertTrue((self.backup_dir / old_backups[3]).exists())
        for backup in backups:
            self.assertEqual(backup.stat().st_mode & 0o777, 0o600)
        self.assertEqual(unrelated.read_bytes(), b"keep this file")

    def test_requires_root(self) -> None:
        result = self.run_installer(fake_uid="1000")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Run this installer as root", result.stderr)
        self.assertEqual(self.apk_calls(), [])

    def test_accepts_supported_25_12_release_series(self) -> None:
        for release in ("25.12", "25.12.0", "25.12.4", "25.12.5", "25.12.9"):
            with self.subTest(release=release):
                self.release_file.write_text(
                    f"DISTRIB_RELEASE='{release}'\n", encoding="utf-8"
                )
                if self.apk_log.exists():
                    self.apk_log.unlink()
                result = self.run_installer()
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn(f"OpenWrt: {release}", result.stdout)

    def test_rejects_unpublished_release_series(self) -> None:
        for release in ("24.12.5", "25.13.0", "26.1.0"):
            with self.subTest(release=release):
                self.release_file.write_text(
                    f"DISTRIB_RELEASE='{release}'\n", encoding="utf-8"
                )
                if self.apk_log.exists():
                    self.apk_log.unlink()
                result = self.run_installer()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("25.12.x", result.stderr)
                self.assertIn("24.10.x", result.stderr)
                self.assertEqual(self.apk_calls(), [])

    def test_rejects_unsupported_package_manager(self) -> None:
        no_apk_bin = self.root / "no-apk-bin"
        no_apk_bin.mkdir()
        (no_apk_bin / "sh").symlink_to("/bin/sh")
        fake_id = no_apk_bin / "id"
        fake_id.write_text("#!/bin/sh\nprintf '%s\\n' 0\n", encoding="utf-8")
        fake_id.chmod(0o755)

        result = self.run_installer(extra_env={"PATH": str(no_apk_bin)})

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("package manager", result.stderr.lower())
        self.assertIn("matching supported package manager", result.stderr)
        self.assertEqual(self.apk_calls(), [])


if __name__ == "__main__":
    unittest.main()
