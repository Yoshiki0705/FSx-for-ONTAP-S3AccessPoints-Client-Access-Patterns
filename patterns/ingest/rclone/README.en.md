# rclone: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: `M` means the step was run on real hardware in this repository and the result was recorded (not necessarily a success). `D` means the official documents say so. `C` means neither ([legend](../../../docs/compatibility-matrix.en.md)).
>
> **Result**: With `provider = AWS`, rclone 1.76.0 succeeded against an Amazon FSx for NetApp ONTAP (FSx for ONTAP) access point alias with `lsf`, `copyto` (upload and download), `sync`, `check --size-only`, `lsl`, `moveto` and `delete` (up to 64 MiB, once each). `force_path_style` gave the same result as `true` and as `false`. Three points need care. A server-side copy fails unless `--s3-storage-class` matches the direction of the copy. `check` cannot compare hashes because the ETag is not an MD5, so `0 differences` does not show that the contents match. `sync` deletes files at the destination that are not in the source. Whether it deletes files written over NFS or SMB was not measured (the Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md) shows where records for the NFS and SMB side are), so run `sync` with `--dry-run` first.
>
> **First run**: create the `[ap]` section in "Configuration file", then run the seven lines of "Verification steps", replacing `<alias>` and `<prefix>`. Both values are in the "Values to replace" table.

## Overview and target use cases

Use `rclone copy`, `copyto`, `sync` and `lsf` to transfer to an access point. The targets are differential sync and transfers across different kinds of remotes (a copy from a public Google Cloud Storage bucket was checked). Server-side copy within one remote ([server-side copy](../../../docs/server-side-copy.en.md)) and [rclone mount](../../streaming/rclone-mount/README.en.md), which mounts as a file system, are separate patterns.

## Prerequisites

- The specification and limits of access points are in the [constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) of the Adoption-Playbook (the index above this repository). They are not copied into this page. The tool version and the sources are in the [tool fact check](../../../docs/tool-facts.en.md).
- The prerequisites for network origin, IAM and the file system user are the same as "Prerequisites" in the [AWS CLI pattern](../aws-cli/README.en.md). `sync` deletes files that exist only at the destination, and `moveto` deletes the source after a successful transfer (rclone documentation). Either way, the role that does the deleting needs `s3:DeleteObject`.
- Credentials: with `env_auth = true`, rclone takes credentials from environment variables or the EC2 instance role when `access_key_id` and `secret_access_key` are empty ([rclone S3 documentation](https://rclone.org/s3/)). The measurements used the EC2 instance role.

## Architecture and flow

rclone keeps the modification time in `X-Amz-Meta-Mtime`, and reading it needs an extra `HEAD`. The modification time seen over NFS was the upload time, not the original time (2026-12-06, once). For multipart or encrypted objects it keeps an MD5 in `X-Amz-Meta-Md5chksum` (rclone S3 documentation). The ETag of an FSx for ONTAP access point object is not an MD5 ([Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)).

## Setup steps

### Values to replace

| Value | Meaning | How to get it |
|---|---|---|
| `<alias>` | The access point alias (of the form `<name>-<metadata>-ext-s3alias`) | `aws fsx describe-s3-access-point-attachments --region <region> --names <access point name> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text` (`<access point name>` is the name you gave it; the same command as the "Values to replace" table in the [AWS CLI pattern](../aws-cli/README.en.md)) |
| `<region>` | The Region of the access point. The measurements used `ap-northeast-1` | The FSx for ONTAP console, or what you specified when you created the file system |
| `<prefix>` | The first part of the key, which maps to a directory in the volume | You decide |
| `<comparison bucket>` | A general purpose bucket used as the source of a server-side copy | You prepare it |

### Configuration file

Find the location of the configuration file with `rclone config file`, and add the following sections to it.

```ini
[ap]
type = s3
provider = AWS
env_auth = true
region = <region>
force_path_style = false
no_check_bucket = true

[gcs]
type = google cloud storage
anonymous = true
```

- `provider = AWS` is required. The rclone documentation gives the default of `force_path_style` as `true`, and says that for AWS rclone sets it to `false` automatically from the provider. In the measurements, even with `true` set explicitly, the `Host` header of the requests was virtual-hosted style and the same operations all succeeded (2026-11-30 and 2026-12-06, once each; [record](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md#other-rclone-operations-with-force_path_style--true)). S3 Access Points accept only virtual-hosted-style requests ([Referencing access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/referencing-access-points-for-fsxn.html)). A configuration with a `provider` other than `AWS` was not measured (reason: out of scope).
- `no_check_bucket = true` skips checking whether the bucket exists and creating it (rclone documentation). Without it, rclone 1.76.1 issued a bucket-creating `PUT` before the upload (2026-12-24; this was checked against a pretend S3 endpoint set up on a local machine without connecting to AWS (the "mock endpoint" below), looking only at the requests the client sends, and it does not reproduce FSx for ONTAP responses). The result against an access point was not measured (reason: out of scope).
- `[gcs]` is needed only when you read from a public Google Cloud Storage bucket.

### Transfer commands

```bash
rclone lsf ap:<alias>/<prefix>/
rclone copyto ./mydoc.txt ap:<alias>/<prefix>/mydoc.txt
rclone copyto ap:<alias>/<prefix>/mydoc.txt ./mydoc.copy.txt
rclone copy ./local-dir ap:<alias>/<prefix>/
# sync makes the destination match the source, so check what will be deleted with --dry-run first
rclone sync --dry-run ./local-dir ap:<alias>/<prefix>/
rclone sync ./local-dir ap:<alias>/<prefix>/
rclone check --size-only ./local-dir ap:<alias>/<prefix>/
# Copy directly from a public Google Cloud Storage bucket
rclone copy gcs:cloud-samples-data/storage ap:<alias>/<prefix>/gcs-import/storage
```

`copy` does not delete files that are missing from the source. `sync` does ("Known constraints").

### Storage class for a server-side copy

When you copy between a bucket and an access point within one remote, specify the storage class that matches the direction. The rclone S3 documentation says that to use a server-side copy, you must use the same remote for the source and the destination. With different remotes, the copy may not be server-side and the data may pass through the client. The rclone documentation also has `--server-side-across-configs`, which allows server-side operations across different configs. In a 256 MiB copy, 0 MiB went through the client with one remote, 531 MiB with two remotes, and 0 MiB with two remotes plus `--server-side-across-configs`; the SHA-256 matched in all three (2026-12-25, once each, [record](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.en.md)). If you use different remotes, compare the client's sent and received bytes (for example from `/proc/net/dev`) before and after the copy.

| Direction of the copy | Option to add | Result without it |
|---|---|---|
| Bucket to access point | `--s3-storage-class FSX_ONTAP` | `InvalidStorageClass` |
| Access point to bucket | `--s3-storage-class STANDARD` | `InvalidArgument: FSX_ONTAP is not allowed` |

```bash
rclone copyto ap:<comparison bucket>/<key> ap:<alias>/<prefix>/<key> --s3-storage-class FSX_ONTAP
rclone copyto ap:<alias>/<prefix>/<key> ap:<comparison bucket>/<key> --s3-storage-class STANDARD
```

## Verification steps

A check that takes a few minutes, when you already have an access point and a client that can connect to it.

```bash
aws s3api list-objects-v2 --bucket <alias> --max-keys 1
rclone lsf ap:<alias>/
echo hello > ./check.txt
rclone copyto ./check.txt ap:<alias>/<prefix>/check.txt
rclone copyto ap:<alias>/<prefix>/check.txt ./check.copy.txt
sha256sum ./check.txt ./check.copy.txt
rclone delete ap:<alias>/<prefix>/check.txt
```

- Line 1 (control): list the same alias with AWS CLI and confirm it succeeds. If it fails here, check IAM, the network origin and the spelling of the alias, not rclone.
- Line 2: it returns a listing. If line 1 succeeds and line 2 fails, check that the configuration file shown by `rclone config file` has an `[ap]` section, `provider = AWS` and `region` (without a configuration file it failed with `didn't find section in config file`; 2026-12-05).
- Line 6: if the two hashes match, the downloaded file is the same as the original (on macOS, use `shasum -a 256`).

## Known constraints

- The constraints on the access point side are in the constraints note of the Adoption-Playbook.
- When you run `rclone sync` against a prefix that NFS or SMB users write to, first run `rclone sync --dry-run` and check that the list of files it would delete contains no file written on the NFS or SMB side. If you cannot check that, use `copy`, which does not delete files at the destination.
  - Basis: the rclone documentation says `sync` deletes files that exist only at the destination ([rclone sync documentation](https://rclone.org/commands/rclone_sync/)).
  - Measured: `sync` deleted files and directories written over NFS that were not in the source. `--dry-run` listed them as deletions, and `copy` kept them (2026-12-25, once each, [record](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.en.md)). The Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md) shows where records for the NFS and SMB side are.
- `sync` deletes data on the volume if you get the direction wrong, so add `--dry-run` the first time. With a local directory of 251 files, deleting one file and running it again deleted the same file at the destination (2026-12-06, once).
- Add the `--s3-storage-class` that matches the direction of a server-side copy (the table is in "Setup steps"). Without it, a server-side copy sends the source's storage class as the storage class of the request to the destination (from reading the rclone 1.76.0 source and from checking requests against a mock endpoint on 2026-12-24). A general purpose bucket object is sent as `STANDARD` and an access point object as `FSX_ONTAP`, so without the option the copy failed as in the table in "Setup steps" (once each, 256 MiB). If you specify `--s3-storage-class`, the value you give takes priority. `copyto` of a local file sends no storage class, so it succeeded without specifying one.
- You can use `copyto` for a source larger than 5 GiB with no extra option. A source that exceeds `--s3-copy-cutoff` (default 4.656 GiB, maximum 5 GiB) makes the copy switch to a multipart copy, and a 6 GiB copy succeeded (2 parts, both directions, once each; [2026-12-06 record](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md)). The Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md) shows where records of the 5 GiB boundary are.
- Do not use the default of `rclone check` or `--checksum` to confirm contents after a migration. The ETag of the access point is not an MD5, so `check` counts the pair as `hashes could not be checked` and prints `0 differences` (the one 64 MiB object and all 251 files, each uploaded as a single part). `0 differences` does not show that the contents match.
- Confirm contents by mounting the volume over NFS, computing `sha256sum` or `md5sum`, and comparing with the original. This method did confirm that the downloaded files matched (2026-12-06 and 2026-12-21). `--size-only` compares sizes only, and 251 files matched.
- `--download` compares by fetching the data, according to the rclone documentation. Against the mock endpoint it issued a `GET` (2026-12-24). Whether it detects a difference in contents against an access point was not measured (reason: out of scope).
- `check` on an object uploaded as multipart was not measured (reason: out of scope; the Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md) shows where records of multipart behavior are).
- When you migrate from another cloud, try a public bucket first. A copy from a public Google Cloud Storage bucket (7 files, 637 bytes in total) to an access point worked without going through a bucket. The md5 read over NFS matched the md5 that Cloud Storage returns (2026-12-21, once). Sources that need authentication, migrations of many files, and large files were not measured (reason: out of scope; the record only checks success or failure).
- Not measured: a `provider` other than `AWS`, large objects and server-side copies with `force_path_style = true`, and migrations from Dropbox and Google Drive (all reason: out of scope). Planning a migration from a SaaS is covered in the Adoption-Playbook [note on SaaS migration](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/playbooks/03-migrate/notes/saas-source-migration-scoping.md) (Japanese).

## How to choose

| Item | Content |
|---|---|
| Suited to | Differential sync and transfers across different kinds of remotes |
| Constraints | `provider = AWS` is required. A server-side copy needs the storage class for its direction. `check` cannot compare hashes. `sync` deletes files at the destination |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

- What remains on the client is the `[ap]` and `[gcs]` sections of the configuration file. Find its location with `rclone config file` and delete them there.
- Whether a failed transfer leaves an incomplete multipart upload was not measured (reason: out of scope; the Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md) shows where records of multipart behavior are). If one remains, list and abort it with the script in the [AWS CLI pattern](../aws-cli/README.en.md).
- Files that `sync` deleted cannot be restored on the S3 side, because access points do not support S3 versioning. Whether a volume Snapshot can restore them was not measured in this repository (reason: out of scope).
- To remove the volume and access point created for a test, follow the cleanup in the [runbook for the hands-on checks](../../../benchmarks/stage3-runbook.en.md).

## Confirmation level and sources

The environment was a UNIX security style volume on a first-generation single-AZ FSx for ONTAP file system in ap-northeast-1, an access point with VPC origin and file system user `root`, and an EC2 instance (Amazon Linux 2023) in the same subnet. Each operation was run once.

| Item | Level | Source |
|---|---|---|
| Published versions | `D` | [rclone releases](https://github.com/rclone/rclone/releases). On 2026-12-24 v1.76.1 (published 2026-12-09) was the latest (v1.76.0 on 2026-12-04) |
| Measured versions | `M` | 1.76.0 (real hardware), 1.76.1 (mock endpoint only, 2026-12-24). 1.76.1 on real hardware and any newer version were not measured |
| S3 backend options | `D` | [rclone S3 documentation](https://rclone.org/s3/), 2026-11-24 and 2026-12-24 |
| Setup steps and verification steps | `M` | [2026-11-24 record](../../../benchmarks/records/2026-11-24-client-tools-stage3.en.md), [2026-11-30 record](../../../benchmarks/records/2026-11-30-client-tools-followup.en.md). Objects up to 64 MiB |
| `sync`, `check`, `mtime` | `M` | [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md) (251 files) |
| Storage class of server-side copy | `M` | [2026-11-24 record](../../../benchmarks/records/2026-11-24-client-tools-stage3.en.md), [2026-11-27 record](../../../benchmarks/records/2026-11-27-client-tools-additional.en.md) (256 MiB), 2026-12-06 record (6 GiB), [2026-12-24 request check](../../../benchmarks/records/2026-12-24-client-request-check.en.md) |
| Copy from Google Cloud Storage | `M` | [2026-12-21 record](../../../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.en.md) |
