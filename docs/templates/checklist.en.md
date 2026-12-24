# <tool>: manual checklist

🌐 **Language**: [日本語](checklist.md) | **English**

> **Note**: A person runs this check by hand and places the filled-in record under `records/`. If any environment field is blank, the record's confirmation level stays `C` (unconfirmed). Do not write personal names or account IDs.

## Target and fields

| Item | Entry |
|---|---|
| Tool name | <tool> |
| Version | (fill in) |
| Date (JST) | (fill in) |
| Pinned Playbook commit | (fill in; the first 12 characters of the Playbook SHA written in `docs/reference-pins.md`) |

## Check items

How to proceed:

1. Run the "Control" row of the table first. If it fails, do not go on to the tool checks; fix the IAM permissions and the access point settings.
2. Run the operations in the table from the top, and write in "Actual result" what succeeded or the full error.
3. In "Expected result", write the behavior the official documents describe. If the actual result matches it, write ✓ under "Pass or fail"; if not, write ✗ and put a log or screenshot under "Evidence file name".

| Operation | Expected result | Actual result | Pass or fail | Evidence file name |
|---|---|---|---|---|
| List |  |  |  |  |
| Get |  |  |  |  |
| Put |  |  |  |  |
| Delete |  |  |  |  |
| Control (without the tool, run `aws s3api list-objects-v2 --bucket <alias> --max-keys 1` with AWS CLI and confirm that it succeeds) |  |  |  |  |

## Environment fields

| Item | Entry |
|---|---|
| Region | (fill in) |
| FSx for ONTAP configuration | (fill in) |
| ONTAP version | (fill in) |
| S3 Access Points settings (no alias) | (fill in) |
| Client host and OS | (fill in) |
| Object size and parallelism | (fill in) |

## Where filled-in records go

Place them in `records/<date>.md`. When you set a matrix cell to `M`, link to that record.
