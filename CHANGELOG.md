# Changelog

## Unreleased
- Added `patterns/ingest/aws-cli/abort-incomplete-uploads.sh` with tests: lists and aborts incomplete multipart uploads on an access point, which has no S3 Lifecycle. Added the 2026-12-21 record (ja/en): an rclone copy from a public Google Cloud Storage bucket to an access point, and a real run of the script.
- Added the 2026-11-30 follow-up record (ja/en): the s5cmd API for a 6 GiB copy from CloudTrail, what rclone `check` reports for a hash-less pair, `force_path_style = true`, the 6 GiB download-and-upload reference, and space usage of an incomplete multipart upload. Updated the pages that had left these open.
- Added the 2026-11-27 additional checks record (ja/en): server-side copy from volume to bucket, copies over 5 GiB, use alongside NFS, and splitting access points. Removed the process notes and open-item lists from the records, runbook, and docs.

- Initial scaffold: repository layout, gates (pins, naming, public safety, ja/en parity, matrix, make targets), CI, templates, and candidate-only pattern stubs.
- Reframed the references: the Playbook is the entry point and holds specifications and limits (pinned by commit SHA), and Serverless-Patterns is a sibling Spoke (pinned by release tag). Renamed `docs/hub-pin.md` to `docs/reference-pins.md`, the `drift-hub` target to `drift-pins`, and the Hub drafts to `drafts/playbook-pr/` and `drafts/playbook-feedback/`.
- Added `docs/use-cases` and `docs/integrations-map` (ja/en), an architecture figure with its generator and font/flow gates, `llms.txt`, and refreshed the README entry points.
