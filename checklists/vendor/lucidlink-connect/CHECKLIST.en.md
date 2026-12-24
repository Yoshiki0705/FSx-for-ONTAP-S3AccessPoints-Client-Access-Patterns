# LucidLink Connect: manual checklist

🌐 **Language**: [日本語](CHECKLIST.md) | **English**

> **Note**: A person runs this check by hand and places the filled-in record under `records/`. If any environment field is blank, the record's confirmation level stays `C` (unconfirmed). Do not write personal names or account IDs. This repository has not tried this tool (reason: budget; it needs an Enterprise plan contract).

## Target and fields

| Item | Entry |
|---|---|
| Tool name | LucidLink Connect |
| Version | (fill in) |
| Date (JST) | (fill in) |
| Pinned Playbook commit | (fill in; the first 12 characters of the Playbook SHA written in `docs/reference-pins.md`) |

## Check items

How to proceed: the detailed steps are in "Verification steps" of the [LucidLink Connect pattern](../../../patterns/streaming/lucidlink-connect/README.en.md).

1. Run the "Control" row of the table first. If it fails, do not go on to the LucidLink checks; fix the IAM permissions and the access point settings.
2. Run the operations in the table from the top, and write in "Actual result" what succeeded or the full error.
3. The "Expected result" is already written in the table. If the actual result matches it, write ✓ under "Pass or fail"; if not, write ✗ and put a log or screenshot under "Evidence file name".

| Operation | Expected result | Actual result | Pass or fail | Evidence file name |
|---|---|---|---|---|
| Control (a read without LucidLink) | With the access key you will register, `aws s3api list-objects-v2 --bucket <alias> --max-keys 1` and a ranged `get-object` succeed |  |  |  |
| Registration | The alias can be registered as external storage (a data store), and the files in the bucket appear in the list. `Can't reach` does not appear |  |  |  |
| Range reads | A linked file opens and can be read from a position in the middle (without waiting for the whole file to download) |  |  |  |
| How an update looks | After the linked file is rewritten on the volume, it can no longer be read in the LucidLink client (as the LucidLink FAQ says). Write, as is, whether it opened or not and the text of any error |  |  |  |
| Write and delete | Not applicable (linked files are read-only) |  |  |  |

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
