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
repository to see the alerts). Findings are informational: the scan itself always
exits 0 and the workflow runs independently of image publishing. Review open
alerts under Security → Code scanning (Tool: Trivy). How fixes ship depends on
the image and channel: the Monday scheduled rebuild republishes `stable` for
both `ib-gateway` and `tws-rdesktop`, picking up OS fixes automatically; the
`latest` tags rebuild only on the next Gateway version bump, so their OS
findings wait for a new release (or a manual rebuild). Note `tws-rdesktop`
also floats on `rdesktop-xfce:latest` -- its base updates alone do not
trigger a rebuild here.
See the [IB Gateway JAR findings][jar-findings] for the scan baseline and
reproduction steps.

[jar-findings]: https://github.com/gnzsnz/ib-gateway-docker/discussions/472
