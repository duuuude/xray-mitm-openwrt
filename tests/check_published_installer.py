"""Compare downloaded release bytes with both guides. Never run the installer."""
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PUBLISHED_URL = "https://github.com/duuuude/xray-mitm-openwrt/releases/download/v0.4.7/install.sh"
PUBLISHED_SHA256 = "48787b593b27697f01cf6f23c504c35e10e3ebcab76676972d222938517e949f"


def download_clause(url):
    return (f"u={url}; (" "{ wget -T 30 -O install.sh $u || { rm -f install.sh && "
            "curl -q -fsSL --proto =https --proto-redir =https --max-time 90 "
            "-o install.sh $u; }; } &&")


def check(url, data):
    if url != PUBLISHED_URL or hashlib.sha256(data).hexdigest() != PUBLISHED_SHA256:
        raise ValueError("Published installer URL or SHA-256 differs from the release pin")
    for name in ("README.md", "README.fa.md"):
        commands = [line for line in (ROOT / name).read_text(encoding="utf-8").splitlines()
                    if line.startswith(("ssh ", "ssh.exe ", "(d=$(mktemp"))]
        if len(commands) != 3 or any(
            download_clause(url) not in line
            or f" = x{PUBLISHED_SHA256} ||" not in line for line in commands
        ):
            raise ValueError(f"{name} does not match the published installer")


if __name__ == "__main__":
    check(sys.argv[1], Path(sys.argv[2]).read_bytes())
    print("Published release bytes match all six README commands.")
