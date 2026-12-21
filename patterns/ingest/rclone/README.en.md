# rclone: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: The version and the S3 backend statements are confirmed from the official documents (`D`, 2026-11-24). Behavior against an FSx for ONTAP access point is as measured below (2026-11-24). One item stays `C`: a `--checksum` comparison on an access point. Measured (2026-11-24): With `force_path_style = false` it reached the alias; `lsf`, `copyto`, download and `delete` worked. `check` could not compare hashes. In the 2026-11-30 follow-up (a different file system, once each), `1 hashes could not be checked` turned out to count a pair whose hash is empty, because the ETag is not an MD5 and there is no `md5chksum` (`0 differences` does not show equal content; [2026-11-30 record](../../../benchmarks/records/2026-11-30-client-tools-followup.en.md)). `lsf` and `copyto` also worked with `force_path_style = true`. A server-side copy from a bucket to the access point failed by default with `InvalidStorageClass` (it sent the source's `STANDARD`) and succeeded with `--s3-storage-class FSX_ONTAP`.

## Overview and target use cases

Use `rclone copy`, `sync`, and `ls` to transfer to an access point. Server-side copy within one remote ([server-side copy](../../../docs/server-side-copy.en.md)) and [rclone mount](../../streaming/rclone-mount/README.en.md), which mounts as a file system, are separate patterns.

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [Playbook note on S3 Access Points constraints](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese). They are not copied into this page. The tool version and the sources are in the [tool fact check](../../../docs/tool-facts.en.md).

## Architecture and flow

rclone keeps the modification time in `X-Amz-Meta-Mtime`, and reading it needs an extra `HEAD`. For multipart or encrypted objects it keeps an MD5 in `X-Amz-Meta-Md5chksum` ([rclone S3 documentation](https://rclone.org/s3/), read on 2026-11-24). The ETag of an FSx for ONTAP access point object is not an MD5 ([Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)).

## Setup steps

The rclone documents do not say how to specify an access point ARN or alias (`C`). S3 Access Points accept only virtual-hosted-style requests ([Referencing access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/referencing-access-points-for-fsxn.html)). The default of rclone's `force_path_style` is `true`, so stage 3 tried a configuration with it set to `false`. `lsf` and `copyto` also reached the alias with `true` ([2026-11-30 record](../../../benchmarks/records/2026-11-30-client-tools-followup.en.md#behavior-with-force_path_style--true), once each).

```ini
[ap]
type = s3
provider = AWS
env_auth = true
region = ap-northeast-1
force_path_style = false
no_check_bucket = true
```

`no_check_bucket` skips checking whether the bucket exists and creating it (rclone documentation).

## Verification steps

Run them in the rclone section of the [stage 3 runbook](../../../benchmarks/stage3-runbook.en.md). As a control that should succeed, first list the same alias with AWS CLI.

## Known constraints

- The constraints on the access point side are in the Playbook.
- Server-side copy happens only when the source and destination use the same remote. The default of `--s3-copy-cutoff` is 4.656 GiB and the maximum is 5 GiB.
- A comparison with `--checksum` assumes the MD5 can be read from the ETag. The result against an FSx for ONTAP access point is unconfirmed (`C`). The ETag of an object uploaded as a single part was `<hex>-1`, not an MD5.
- A migration from another cloud can use an access point as its destination. A copy from a public Google Cloud Storage bucket (7 files) worked without going through a bucket, and the md5 read over NFS matched the source ([2026-12-21 record](../../../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.en.md)).

## How to choose

| Item | Content |
|---|---|
| Suited to | Differential sync and transfers across different kinds of remotes |
| Constraints | A virtual-hosted-style setting is expected to be needed. The result of `--checksum` is unconfirmed |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

A configuration file remains on the client. The configuration created in stage 3 is removed by the cleanup script in the runbook.

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| Current version (v1.76.0) | `D` | [rclone releases](https://github.com/rclone/rclone/releases), 2026-12-04 (unchanged since 2026-11-24) |
| S3 backend options | `D` | [rclone S3 documentation](https://rclone.org/s3/), 2026-11-24 |
| Setup steps | `C` | - |
| Verification steps | `M` | [2026-11-24 record](../../../benchmarks/records/2026-11-24-client-tools-stage3.en.md), [2026-11-30 record](../../../benchmarks/records/2026-11-30-client-tools-followup.en.md) |
| Copy from Google Cloud Storage | `M` | [2026-12-21 record](../../../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.en.md) |
