# Security policy

## Reporting a vulnerability

Use [Report a vulnerability](https://github.com/gnzsnz/ib-gateway-docker/security/advisories/new)
to report a suspected vulnerability in this repository's Docker build, scripts,
or configuration privately. Include the image tag and digest, platform, affected
component and version, and a description of the expected impact. Remove account
details, credentials, and tokens from logs or attachments.

For a vulnerability in IB Gateway or a library bundled by Interactive Brokers,
report the underlying issue to Interactive Brokers through its support channels.
If the Docker packaging affects exposure or needs a change, include that detail
in the report to this project.

## Image scanning

The [image scan workflow](.github/workflows/image-security-scan.yml) scans the
published IB Gateway and TWS images (stable and latest channels) weekly and on
demand for Linux amd64 and arm64. Each scan publishes a JSON report with all
severities and a SARIF report for MEDIUM and above. SARIF uploads to GitHub
code scanning automatically on the default branch (enable code scanning for the
repository to see the alerts). A reporter job files one issue per
image:channel listing fixable HIGH/CRITICAL findings in OS packages
(IB-bundled JAR findings stay in the SARIF/JSON reports, see below), and
closes it once the scan is clean -- the scan itself always exits 0, so the
issue is the notification. The Monday stable rebuild picks up OS fixes
automatically; `latest` needs a Gateway version bump or a manual rebuild.
See the [IB Gateway JAR findings][jar-findings] for the scan baseline and
reproduction steps.

[jar-findings]: https://github.com/gnzsnz/ib-gateway-docker/discussions/472
