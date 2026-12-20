#!/usr/bin/env python3
"""ClawGuard deterministic scanner: regex rules, JSON findings, no LLM."""
import argparse, json, re, sys
from pathlib import Path

RULES = [
    ("CG001", "critical", "Hardcoded secret",
     re.compile(r"""(?i)(api[_-]?key|secret|password|token)\s*=\s*['"][^'"]{8,}['"]""")),
    ("CG002", "critical", "AWS access key ID",
     re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("CG003", "critical", "Private key material",
     re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("CG004", "high", "Dynamic code execution (eval/exec)",
     re.compile(r"\b(eval|exec)\s*\(")),
    ("CG005", "high", "Shell command execution",
     re.compile(r"\b(os\.system|os\.popen)\s*\(")),
    ("CG006", "high", "subprocess with shell=True",
     re.compile(r"subprocess\.\w+\([^)]*shell\s*=\s*True")),
    ("CG007", "high", "Unsafe deserialization (pickle)",
     re.compile(r"\bpickle\.loads?\s*\(")),
    ("CG008", "medium", "yaml.load without SafeLoader",
     re.compile(r"yaml\.load\((?!.*SafeLoader)")),
    ("CG009", "high", "Possible SQL injection (string-built query)",
     re.compile(r"""(?i)(execute|executemany)\s*\(\s*(f['"]|['"][^'"]*['"]\s*[%+])""")),
    ("CG010", "medium", "TLS verification disabled",
     re.compile(r"verify\s*=\s*False")),
    ("CG011", "low", "Weak hash (md5/sha1)",
     re.compile(r"hashlib\.(md5|sha1)\s*\(")),
]

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv"}
REDACT_RULES = {"CG001", "CG002", "CG003"}

def make_snippet(rule_id, line):
    text = line.strip()[:160]
    if rule_id not in REDACT_RULES:
        return text
    # Preserve the assignment shape, never the secret value.
    text = re.sub(r"""(['"])[^'"]*(['"])""", r"\1[REDACTED]\2", text)
    text = re.sub(r"\bAKIA[0-9A-Z]{16}\b", "[REDACTED]", text)
    text = re.sub(r"-----BEGIN .*?PRIVATE KEY-----", "[REDACTED PRIVATE KEY HEADER]", text)
    return text
TEXT_EXT = {".py", ".js", ".ts", ".sh", ".yml", ".yaml", ".json", ".env", ".txt", ".md"}

def scan_file(path: Path, root: Path):
    findings = []
    try:
        lines = path.read_text(errors="ignore").splitlines()
    except OSError:
        return findings
    for lineno, line in enumerate(lines, 1):
        for rule_id, severity, title, pattern in RULES:
            if pattern.search(line):
                findings.append({
                    "rule": rule_id, "severity": severity, "title": title,
                    "file": str(path.relative_to(root)), "line": lineno,
                    "snippet": make_snippet(rule_id, line),
                })
    return findings

def scan(root: Path):
    findings = []
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix in TEXT_EXT:
            findings.extend(scan_file(path, root))
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    return sorted(findings, key=lambda f: (order[f["severity"]], f["file"], f["line"]))

def main():
    ap = argparse.ArgumentParser(description="ClawGuard scanner")
    ap.add_argument("path", nargs="?", default="inbox")
    ap.add_argument("--json", dest="json_out", default=None)
    args = ap.parse_args()
    root = Path(args.path).resolve()
    findings = scan(root)
    for f in findings:
        print(f"[{f['severity'].upper():8}] {f['rule']} {f['file']}:{f['line']} {f['title']}")
    print(f"\n{len(findings)} finding(s) in {root}")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(findings, indent=2))
        print(f"Wrote {args.json_out}")
    sys.exit(1 if any(f["severity"] in ("critical", "high") for f in findings) else 0)

if __name__ == "__main__":
    main()
