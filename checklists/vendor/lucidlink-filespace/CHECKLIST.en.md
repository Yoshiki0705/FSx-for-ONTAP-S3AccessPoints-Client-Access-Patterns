# LucidLink filespace on your own storage: manual checklist

🌐 **Language**: [日本語](CHECKLIST.md) | **English**

> **Note**: A person runs this check by hand and places the filled-in record under `records/`. If any environment field is blank, the record's confirmation level stays `C` (unconfirmed). Do not write personal names or account IDs. This repository has not tried this tool (reason: budget; it needs an Enterprise plan contract).

## Target and fields

| Item | Entry |
|---|---|
| Tool name | LucidLink filespace (Bring your own storage) |
| Version | (fill in) |
| Date (JST) | (fill in) |
| Pinned Playbook commit | (fill in; the first 12 characters of the Playbook SHA written in `docs/reference-pins.md`) |

## Check items

How to proceed: the detailed steps are in "Verification steps" of the [LucidLink filespace pattern](../../../patterns/streaming/lucidlink-filespace/README.en.md).

1. Run the "Control" row of the table first. If it fails, do not go on to the LucidLink checks; fix the IAM permissions and the access point settings.
2. Run the operations in the table from the top, and write in "Actual result" what succeeded or the full error.
3. The "Expected result" is already written in the table. If the actual result matches it, write ✓ under "Pass or fail"; if not, write ✗ and put a log or screenshot under "Evidence file name".

| Operation | Expected result | Actual result | Pass or fail | Evidence file name |
|---|---|---|---|---|
| Control (reads and writes without LucidLink) | With the access key you will register, `aws s3api put-object` and `get-object` succeed and the content matches |  |  |  |
| Registration | Giving the alias as the store, the filespace initialization completes. If it fails, write the full error |  |  |  |
| Put | One file can be written into the filespace |  |  |  |
| What the volume holds | Over NFS or SMB, the original file is not visible and only blocks in LucidLink's own format are present (as the LucidLink FAQ says). Write, as is, what you saw |  |  |  |
| Delete | The documents do not say. Write, as is, what the volume holds after the file is removed from the filespace |  |  |  |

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
