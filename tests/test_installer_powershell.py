"""Verify the README's native argument boundary without ever launching SSH."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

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


if __name__ == "__main__":
    if sys.argv[1:2] == ["--probe"]:
        sys.exit(0 if sys.argv[2:] == ["root@192.168.1.1", os.environ["EXPECTED_PAYLOAD"]] else 1)
    unittest.main()
