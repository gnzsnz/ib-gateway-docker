"""File or close one issue per image:channel for fixable HIGH/CRITICAL findings.

Reads Trivy trivy.json reports from reports/<trivy-image-channel-arch>/,
aggregates fixable (FixedVersion set) HIGH/CRITICAL CVEs per image:channel,
and creates -- or comments on, or closes -- a tracked issue identified by an
HTML marker in its body. RUN_URL env var links back to the scan run.
"""

import glob
import hashlib
import json
import os
import subprocess
from collections import defaultdict

SEVERITIES = {"HIGH", "CRITICAL"}


def gh(*args):
    return subprocess.run(
        ["gh", *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def main():
    reports = sorted(glob.glob("reports/*/trivy.json"))

    # findings[(image, channel)][cve] = {severity, title, entries}
    findings = defaultdict(dict)
    seen = set()
    for path in reports:
        # artifact dir: trivy-<image>-<channel>-<arch>, image may contain dashes
        parts = os.path.basename(os.path.dirname(path)).split("-")
        arch = parts[-1]
        image, channel = "-".join(parts[1:-2]), parts[-2]
        seen.add((image, channel))
        with open(path) as f:
            data = json.load(f)
        for result in data.get("Results", []):
            # OS packages only: a rebuild fixes these. IB-bundled JARs
            # (lang-pkgs, see discussion #472) are IB's to fix and would
            # otherwise keep the issue open forever.
            if result.get("Class") != "os-pkgs":
                continue
            for vuln in result.get("Vulnerabilities") or []:
                if vuln.get("Severity") not in SEVERITIES:
                    continue
                if not vuln.get("FixedVersion"):
                    continue  # nothing actionable: no fixed version published
                cve = vuln["VulnerabilityID"]
                entry = findings[(image, channel)].setdefault(
                    cve,
                    {
                        "severity": vuln["Severity"],
                        "title": vuln.get("Title", ""),
                        "entries": set(),
                    },
                )
                entry["entries"].add(
                    (
                        vuln.get("PkgName", "?"),
                        vuln.get("InstalledVersion", "?"),
                        vuln["FixedVersion"],
                        arch,
                    )
                )

    run_url = os.environ["RUN_URL"]
    all_open = json.loads(
        gh("issue", "list", "--state", "open", "--limit", "100",
           "--json", "number,title")
    )
    for image, channel in sorted(seen):
        title = f"Trivy: fixable HIGH/CRITICAL vulnerabilities in {image}:{channel}"
        existing = [i["number"] for i in all_open if i["title"] == title]
        cves = findings.get((image, channel), {})
        if cves:
            fingerprint = hashlib.sha256(
                "\n".join(sorted(cves)).encode()
            ).hexdigest()[:12]
            fp_marker = f"<!-- trivy-fingerprint {fingerprint} -->"
            if existing:
                blob = gh(
                    "issue", "view", str(existing[0]),
                    "--json", "body,comments", "--jq",
                    ".body + (.comments | map(.body) | join(\"\n\"))",
                )
                if fingerprint in blob:
                    continue  # same CVE set already reported: stay quiet
            lines = [
                fp_marker,
                f"Trivy found **{len(cves)}** fixable HIGH/CRITICAL vulnerabilities",
                f"in OS packages of `ghcr.io/gnzsnz/{image}:{channel}`.",
                "",
                "| CVE | Severity | Package | Installed | Fixed | Arch |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
            for cve in sorted(cves):
                info = cves[cve]
                for pkg, installed, fixed, arch in sorted(info["entries"]):
                    lines.append(
                        f"| {cve} | {info['severity']} | {pkg} "
                        f"| {installed} | {fixed} | {arch} |"
                    )
            lines += [
                "",
                f"Full JSON/SARIF reports: {run_url}",
                "The Monday stable rebuild picks these up automatically; "
                "`latest` needs a Gateway version bump or a manual rebuild.",
            ]
            body = "\n".join(lines)
            if existing:
                gh("issue", "comment", str(existing[0]), "--body", body)
            else:
                gh("issue", "create", "--title", title, "--body", body)
        elif existing:
            gh(
                "issue", "comment", str(existing[0]), "--body",
                f"No fixable HIGH/CRITICAL OS vulnerabilities detected. "
                f"Closing.\n\n{run_url}",
            )
            gh("issue", "close", str(existing[0]))


if __name__ == "__main__":
    main()
