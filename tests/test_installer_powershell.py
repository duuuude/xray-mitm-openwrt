"""Verify the README's native argument boundary without ever launching SSH."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from check_published_installer import PUBLISHED_SHA256, PUBLISHED_URL
from test_installer_download import FeedKeyDownloadTests  # shared unittest cases

ROOT = Path(__file__).resolve().parents[1]


class PowerShellBootstrap(unittest.TestCase):
    def test_native_arguments(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        line = next(s for s in readme.splitlines() if s.startswith("ssh.exe "))
        target, literal = line.split(" ", 2)[1:]
        self.assertEqual(target, "root@192.168.1.1")
        self.assertRegex(literal, r"^'[^'\r\n]+'$")
        self.assertIn(f"ssh {target} {literal}\n", readme)
        self.assertIn(line + "\n", (ROOT / "README.fa.md").read_text(encoding="utf-8"))
        # Replace only the executable with a native argv recorder. No network.
        command = "& $env:PROBE_PYTHON $env:PROBE_SCRIPT --probe " + target + " " + literal
        command += "\nexit $LASTEXITCODE"
        modes = [("pwsh", mode) for mode in ("Standard", "Legacy")]
        if os.name == "nt":
            modes.append(("powershell.exe", None))
        if os.name != "nt" and not shutil.which("pwsh"):
            self.skipTest("PowerShell unavailable on this host")
        for shell, mode in modes:
            with self.subTest(shell=shell, mode=mode):
                self.assertIsNotNone(shutil.which(shell))
                prefix = ""
                if mode:
                    prefix = ("if (!(Get-Variable PSNativeCommandArgumentPassing -ErrorAction SilentlyContinue)) { exit 2 }; "
                              f"$PSNativeCommandArgumentPassing = '{mode}'; ")
                subprocess.run(
                    [shell, "-NoProfile", "-NonInteractive", "-Command", prefix + command],
                    env=dict(os.environ, PROBE_PYTHON=sys.executable,
                             PROBE_SCRIPT=str(Path(__file__).resolve()),
                             EXPECTED_PAYLOAD=literal[1:-1]),
                    check=True, timeout=30,
                )


def simulate_router(payload):
    # The native probe receives exactly what SSH would forward. Git Bash
    # provides a POSIX shell on Windows. No downloads or installer execution.
    shell = (Path(os.environ["ProgramFiles"]) / "Git/bin/bash.exe"
             if os.name == "nt" else Path("/bin/bash"))
    fixture = b"fixture only"
    assert payload.count(PUBLISHED_SHA256) == 1
    command = payload.replace(PUBLISHED_SHA256, hashlib.sha256(fixture).hexdigest())
    stubs = """
export PATH=/usr/bin:/bin:$PATH
curl() {
    echo curl
    test "${!#}" = "$EXPECTED_URL" || return 1
    if test "$MODE" = timeout; then printf partial > install.sh; return 28; fi
    printf 'fixture only' > install.sh
}
wget() {
    echo wget
    test ! -e install.sh && test "${!#}" = "$EXPECTED_URL" || return 1
    printf 'fixture only' > install.sh
}
sh() { test "$1" = install.sh && echo verified; }
"""
    with tempfile.TemporaryDirectory() as tmp:
        for mode, expected in (("success", ["curl", "verified"]),
                               ("timeout", ["curl", "wget", "verified"])):
            result = subprocess.run(
                [str(shell), "--noprofile", "--norc", "-c", stubs + command],
                env=dict(os.environ, EXPECTED_URL=PUBLISHED_URL, MODE=mode),
                cwd=tmp, check=True, capture_output=True, text=True, timeout=15,
            )
            assert result.stdout.splitlines() == expected, result.stdout


if __name__ == "__main__":
    if sys.argv[1:2] == ["--probe"]:
        if sys.argv[2:] != ["root@192.168.1.1", os.environ["EXPECTED_PAYLOAD"]]:
            sys.exit(1)
        simulate_router(sys.argv[3])
        sys.exit(0)
    unittest.main()
