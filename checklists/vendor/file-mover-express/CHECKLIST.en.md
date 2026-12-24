# File Mover Express: manual checklist

🌐 **Language**: [日本語](CHECKLIST.md) | **English**

> **Note**: Version 1.2.0 of this tool (the Linux CLI) was measured on a real environment on 2026-12-06 ([record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md#file-mover-express-ingesting-media-into-the-volume)). Download succeeded, and upload failed with `InvalidStorageClass`. Fill in this table only to check again with a different version or different settings. A person runs it by hand and places the filled-in record under `records/`. If any environment field is blank, the record's confirmation level stays `C` (unconfirmed). Do not write personal names or account IDs.

## Target and fields

| Item | Entry |
|---|---|
| Tool name | File Mover Express |
| Version | (fill in; the measured one is 1.2.0) |
| Date (JST) | (fill in) |
| Pinned Playbook commit | (fill in; the first 12 characters of the Playbook SHA written in `docs/reference-pins.md`) |

## Check items

How to proceed: the detailed steps are in "Verification steps" of the [File Mover Express pattern](../../../patterns/ingest/file-mover-express/README.en.md).

1. Run the "Control" row of the table first. If it fails, do not go on to the tool checks; fix the IAM permissions and the access point settings.
2. Run the operations in the table from the top, and write in "Actual result" what succeeded or the full error.
3. The "Expected result" is already written in the table. If the actual result matches it, write ✓ under "Pass or fail"; if not, write ✗ and put a log or screenshot under "Evidence file name". For a row whose expected result says "not measured", write neither ✓ nor ✗ under "Pass or fail"; write only the actual result.

| Operation | Expected result | Actual result | Pass or fail | Evidence file name |
|---|---|---|---|---|
| Control (a write without the tool) | `aws s3api put-object` succeeds both without `--storage-class` and with `--storage-class FSX_ONTAP`, and `--storage-class STANDARD` fails with `InvalidStorageClass` (the access point accepted no storage class specified and `FSX_ONTAP`; 2026-12-06 record) |  |  |  |
| List | Not measured with 1.2.0. The AWS compatibility table lists `ListObjectsV2` as supported. Write the result as is |  |  |  |
| Get | With 1.2.0 it succeeded, and the SHA-256 of the retrieved file matched the original |  |  |  |
| Put | With 1.2.0, uploads of 1 MiB, 100 MiB and a text file failed with `InvalidStorageClass`, and changing the `storageClass` setting to `FSX_ONTAP` and others made no difference. Check whether another version succeeds |  |  |  |
| Delete | Not measured with 1.2.0. The AWS compatibility table lists `DeleteObject` as supported. Write the result as is |  |  |  |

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
