#!/usr/bin/env python3
"""Fail if tracked files contain credential-shaped values.

Reports file, line, and pattern name only. Matched values are never printed.
"""
import re
import subprocess
import sys
from pathlib import Path

PATTERNS = {
    "google-api-key": re.compile(r"AIza[0-9A-Za-z_-]{20,}"),
    "github-token": re.compile(r"(?:gh[pousr]_[0-9A-Za-z]{20,}|github_pat_[0-9A-Za-z_]{20,})"),
    "aws-access-key": re.compile(r"(?:AKIA|ASIA)[0-9A-Z]{16}"),
    "private-key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "manifest-credential-value": re.compile(
        r'"name": "[^"]*(?:API_KEY|ClientToken|AUTH_CODE|CLIENT_KEY)"\s*,\s*"value": "(?!\[REDACTED\])[^"]+"'
    ),
}


def main():
    repo = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    files = subprocess.check_output(
        ["git", "-C", str(repo), "ls-files", "-z"]
    ).decode().split("\0")
    findings = []
    for name in files:
        if not name:
            continue
        path = repo / name
        try:
            text = path.read_text(errors="ignore")
        except OSError:
            continue
        for pattern_name, pattern in PATTERNS.items():
            for match in pattern.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                findings.append(f"{name}:{line}: {pattern_name}")
    if findings:
        print("\n".join(sorted(findings)))
        return 1
    print("secret scan: clean")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
