# Security policy

## Reporting a vulnerability

Please report security problems privately through GitHub:
go to the repository's **Security** tab and choose **Report a vulnerability**
(GitHub private vulnerability reporting).

Please do not open a public issue for security problems. Include steps to reproduce
and the version or commit you tested. We will acknowledge the report, keep you updated,
and credit you in the advisory if you want.

## Scope

placeprobe is meant to run locally or for a small trusted group. Things we treat as
security issues include:

- bypassing `PLACEPROBE_API_TOKEN`
- image metadata (EXIF, GPS) surviving into stored files or model requests
- images kept past the retention window
- path traversal, cross-site request forgery, or script injection in the web UI

Wrong or misleading model output is a known limitation, not a vulnerability.

## Supported versions

Only the latest release on `main` receives fixes.
