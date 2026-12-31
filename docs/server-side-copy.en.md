# Server-side copy and client tools

🌐 **Language**: [日本語](server-side-copy.md) | **English**

> **Level**: This page holds the arguments that trigger a server-side copy and the results I measured on a real file system. I checked a 256 MiB copy on 2026-11-24, and copies whose source is larger than 5 GiB on 2026-11-27 and 2026-12-06, once each with AWS CLI, s5cmd and rclone. The real-hardware checks ran on a first-generation `SINGLE_AZ_1` file system in ap-northeast-1 (UNIX security style volume, Amazon Linux 2023 EC2 client). The 2026-12-24 check, which did not connect to AWS, shows only the headers the clients send and does not show access point responses.
> **Another observation in the Playbook (2026-12-21)**: the Playbook [note (ja)](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/access-point-to-bucket-copy-denied.md) records that `CopyObject` and `UploadPartCopy` with an access point as the source and a general purpose bucket as the destination returned `403 AccessDenied` in all nine conditions tried in a separate check (copies from a bucket to an access point succeeded). The bucket-destination results on this page (for example rclone on 2026-11-27) are earlier, one observation each. If you rely on copies whose source is an access point, try one in your own environment first. A re-run in this repository on 2027-01-01 ([record](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.en.md)) also returned `AccessDenied` for `CopyObject` and `UploadPartCopy` in that direction, while reading and the copy from a bucket to the access point succeeded (once each).

In 2026-11, S3 Access Points made it possible to copy on the server side, with `CopyObject` and `UploadPartCopy`, between Amazon S3 general purpose buckets and FSx for ONTAP volumes within one Region ([What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/s3-access-points-server-side-copy-fsx/), read on 2026-11-24). Before that, server-side copy was unavailable, and each object had to be downloaded and uploaded again. This page sorts out whether each client tool uses the new path or falls back to download and upload.

The records behind this are:

- The 256 MiB copy (AWS CLI, s5cmd, rclone): the [2026-11-24 record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md#server-side-copy-results).
- Copies whose source is larger than 5 GiB: the [2026-11-27 record](../benchmarks/records/2026-11-27-client-tools-additional.en.md) and the [2026-12-06 record](../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md#6-gib-server-side-copies-between-the-volume-and-a-bucket). The 5 GiB boundary is also in the Playbook (FSx-for-ONTAP-Adoption-Playbook) [constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese).
- CloudTrail showing `CopyObject` for the 6 GiB s5cmd copy: the [2026-11-30 record](../benchmarks/records/2026-11-30-client-tools-followup.en.md#s5cmd-copy-from-a-bucket-to-an-access-point-6-gib).
- rclone sending the source's storage class (from the headers of requests sent to a mock endpoint, an S3 endpoint I started locally without connecting to AWS): the [2026-12-24 record](../benchmarks/records/2026-12-24-client-request-check.en.md).
- Mountpoint for Amazon S3 has no argument that triggers a server-side copy (a reading of the documents; `C`). The results of mounting and file operations are in the [2026-11-24 record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md).

## Split of responsibility with the Playbook

| Topic | Where it lives | Content |
|---|---|---|
| Whether the API works, and its constraints (copy combinations, SSE-FSX encryption, the `FSX_ONTAP` storage class, per-API measurements) | Playbook | The section ["Server-side copy between a bucket and another Access Point"](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md#バケットと別の-access-point-の間のサーバー側のコピー) of the constraints note (Japanese) |
| Which tool issues a server-side copy, and with which arguments | This repository | The table below and the section on the evidence used to judge |
| Hands-on checks of general file-level and block-level copy and migration tools (DataSync, rsync, robocopy, XCP and others) | A Playbook issue (hands-on checks of copy and migration tools) | Not covered here |

The boundary is the path. The Playbook issue covers tools that go through NFS, SMB or iSCSI. This repository covers only client tools that reach S3 Access Points over the S3 API (AWS CLI, s5cmd, rclone, Mountpoint for Amazon S3 and similar).

## Measured results per tool

| Tool | Arguments that trigger a server-side copy | Measured result | Confirmation level |
|---|---|---|---|
| AWS CLI | `aws s3 cp s3://<bucket>/<key> s3://<alias>/<key>` (swap source and destination when the destination is the bucket) | In the 256 MiB copy from a bucket to an access point, `aws s3 cp` issued `UploadPartCopy` 32 times and `aws s3api copy-object` issued `CopyObject`; both succeeded. The 256 MiB copy from an access point to a bucket also succeeded with both. With a 6 GiB source, `aws s3 cp` succeeded in both directions and `aws s3api copy-object` failed with `InvalidRequest` in both directions. Without the argument, the 256 MiB and 6 GiB copies succeeded. The results so far are real-hardware results with AWS CLI 2.38.0. In a check that did not connect to AWS (AWS CLI 2.38.3), `aws s3 cp` did not accept `--storage-class FSX_ONTAP` and failed in CLI validation before sending a request, while `aws s3api` accepted it ([record](../benchmarks/records/2026-12-24-client-request-check.en.md)) | `M` |
| s5cmd | `s5cmd cp s3://<bucket>/<key> s3://<alias>/<key>` | The 256 MiB copy succeeded in both directions. Its log shows no API names, so I judged it from the client's sent and received bytes being far smaller than the object, and from matching hashes. With a 6 GiB source it failed with `InvalidRequest` in both directions. For the 6 GiB copy from the bucket to the access point, CloudTrail showed one `CopyObject`. The s5cmd README says copies above 5GB are not supported | `M` (256 MiB: judged from the client's sent and received bytes and the hash; 6 GiB: one `CopyObject` in CloudTrail, failed with `InvalidRequest`) |
| rclone | When the destination is the access point: `rclone copyto <remote>:<bucket>/<key> <remote>:<alias>/<key> --s3-storage-class FSX_ONTAP`. When the destination is the bucket: `rclone copyto <remote>:<alias>/<key> <remote>:<bucket>/<key> --s3-storage-class STANDARD`. Both run within one remote | The default command without `--s3-storage-class` failed in both directions (256 MiB; bucket to access point with `InvalidStorageClass`, access point to bucket with `InvalidArgument: FSX_ONTAP is not allowed`). In a server-side copy, rclone attaches the source object's storage class to the request for the destination (the failed `CopyObject` of the default command on 2026-11-24 carried `X-Amz-Storage-Class: STANDARD`; on 2026-12-24 a mock endpoint also showed it sending the value returned by the source's `HEAD` unchanged). A bucket object is sent as `STANDARD` and an access point object as `FSX_ONTAP`, and the destination rejects it. With `--s3-storage-class`, that value took precedence and the copy succeeded (256 MiB and 6 GiB, both directions) | `M` (fails without the argument) |
| Mountpoint for Amazon S3 | None | The documents give no argument that triggers a server-side copy. A `cp` between two mounts is expected to read and then write (unconfirmed). Rename applies only to S3 Express One Zone | `C` |

When the source is larger than 5 GiB (5,368,709,120 bytes), `aws s3api copy-object` and `s5cmd cp` issue a single `CopyObject` and fail with `InvalidRequest`. `aws s3 cp` and `rclone copyto` succeeded (6 GiB, both directions, once each). In the 6 GiB copy from the bucket to the access point, `aws s3 cp` used `UploadPartCopy`, and the rclone log showed a two-part multipart copy. If you copy large objects with `aws s3api copy-object` or `s5cmd cp`, first check that they fit in 5 GiB.

## Evidence used to judge

In the 2026-11-24 check, I confirmed which API was issued by combining, for each tool, the pieces of the following three that were available. For AWS CLI and rclone I used 1 and 2. For s5cmd, whose log shows no API names, I judged from 2 alone. I read 3 only for the 6 GiB s5cmd copy. The steps are in this repository's runbook for the real-environment check ([stage3-runbook.en.md](../benchmarks/stage3-runbook.en.md)).

1. The client's debug output: `--debug` for AWS CLI, `-vv --dump headers` for rclone.
2. The client's sent and received bytes, and the hash of the destination's content: take the difference of `/proc/net/dev` before and after the copy, and compare hashes. A server-side copy of a 256 MiB object leaves a difference far smaller than the object size. A download plus upload pushes the difference toward twice the size.
3. CloudTrail data events: read the `eventName` of `CopyObject` and `UploadPartCopy`. I read them for the 6 GiB s5cmd copy ([2026-11-30 record](../benchmarks/records/2026-11-30-client-tools-followup.en.md#s5cmd-copy-from-a-bucket-to-an-access-point-6-gib)). Reading CloudTrail data events needs a trail created for the purpose, so the runbook makes it an approval item and the scripts do not include it.

As a control that should succeed, I first copied the same object directly with `aws s3api copy-object` and confirmed that the first and second pieces of evidence show the shape of a server-side copy. To repeat the check, a dry run first prints the commands that would be assembled.

```bash
benchmarks/scripts/stage3-measure.sh --dry-run --case server-side-copy
```
