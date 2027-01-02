# AWS CLI: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: `M` means the step was run on real hardware in this repository and the result was recorded (not necessarily a success). `D` means the official documents say so. `C` means neither ([legend](../../../docs/compatibility-matrix.en.md)).
>
> **Result**: Against an Amazon FSx for NetApp ONTAP (FSx for ONTAP) access point, with both the alias and the ARN, `aws s3 ls`, `cp` (1 MiB and 64 MiB), `sync` and `rm` succeeded, and the hash of the downloaded 64 MiB file matched the original (AWS CLI 2.38.0 and 2.43.2, once each). `aws s3 cp` from a bucket to the access point became a server-side copy with `UploadPartCopy` (256 MiB). Two operations failed: `aws s3 cp --no-overwrite` from a local file (`NotImplemented`), and `aws s3api copy-object` with a source larger than 5 GiB (`InvalidRequest`).
>
> **First run**: run the six lines of "Verification steps" below, replacing `<alias>` and `<prefix>`. Both values are in the "Values to replace" table. Run the commands from a client inside the same VPC as the file system, with AWS CLI set to the Region of the access point ("Prerequisites").

## Overview and target use cases

Use `aws s3` (the high-level commands) and `aws s3api` (the per-API commands) to read, write, and copy through an access point. The targets are bulk transfers in scripts and scheduled jobs, and server-side copy between a bucket and an access point ([server-side copy](../../../docs/server-side-copy.en.md)).

## Prerequisites

- The specification and limits of access points are in the [constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) of the Adoption-Playbook (the index above this repository). They are not copied into this page. The tool version and the sources are in the [tool fact check](../../../docs/tool-facts.en.md).
- Network origin: the measured client was an EC2 instance in the same subnet as the file system, reaching S3 through a gateway VPC endpoint (2026-11-24). Listing a VPC-origin access point from outside the VPC returned `AccessDenied` (2026-11-27, once).
- IAM: the client's role needs permissions whose `Resource` is the access point ARN. Object operations (`s3:GetObject`, `s3:PutObject`, `s3:DeleteObject`) apply to `<access point ARN>/object/*`, and listing (`s3:ListBucket`) applies to the ARN itself. When you copy from a bucket to the access point with `aws s3 cp`, the AWS CLI documentation says the default `--copy-props default` may make extra `HeadObject`, `GetObjectTagging` and `PutObjectTagging` calls in a multipart copy ([cp reference](https://docs.aws.amazon.com/cli/latest/reference/s3/cp.html), read on 2026-12-24). So also grant `s3:GetObjectTagging` and `s3:PutObjectTagging` on `<access point ARN>/object/*`. An upload larger than 8 MiB is multipart ("Architecture and flow"), so also grant `s3:AbortMultipartUpload`, which aborting a multipart upload uses, on `<access point ARN>/object/*`. The AWS documentation says aborting requires this permission (the permissions table in [Uploading and copying objects using multipart upload](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html), read on 2026-12-24). The role used in the measurements allowed the two tagging permissions plus `s3:AbortMultipartUpload` and `s3:ListMultipartUploadParts`, and I did not run a copy with them removed (reason: out of scope). The role that runs the script in "Cleanup and rollback" also needs `s3:ListBucketMultipartUploads`. The policy of that role is [stage3-instance-policy.json](../../../benchmarks/stage3-instance-policy.json) (the names and the bucket name are values for the test environment). The source bucket of a server-side copy needs `s3:GetObject` and `s3:ListBucket`. Also grant `s3:GetObjectTagging`, which reads the source tags (the measured role allowed it).
- File system user: in addition to IAM, the permissions of the file system user set on the access point decide ([FSx for ONTAP User Guide](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/s3-ap-manage-access-fsxn.html)).

## Architecture and flow

S3 decides with the client's IAM credentials, then the permissions of the file system user set on the access point decide. `aws s3 cp` switches between a single `PutObject` and a multipart upload by object size. AWS CLI 2.38.3 sent objects up to exactly 8 MiB (8,388,608 bytes) as a single `PutObject`, and larger ones as multipart ([2026-12-24 request check](../../../benchmarks/records/2026-12-24-client-request-check.en.md)). That check ran against a pretend S3 endpoint set up on a local machine without connecting to AWS (the "mock endpoint" below), and looked only at the requests (headers) the client sends. It is not a reproduction of FSx for ONTAP responses.

## Setup steps

### Values to replace

| Value | Meaning | How to get it |
|---|---|---|
| `<alias>` | The access point alias (of the form `<name>-<metadata>-ext-s3alias`) | `aws fsx describe-s3-access-point-attachments --region <region> --names <access point name> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text` |
| `<access point ARN>` | The access point ARN | The same command, with `--query` set to `S3AccessPointAttachments[0].S3AccessPoint.ResourceARN` |
| `<region>` | The Region of the access point. The measurements used `ap-northeast-1` | The FSx for ONTAP console, or what you specified when you created the file system |
| `<prefix>` | The first part of the key, which maps to a directory in the volume (for example `data/`) | You decide |
| `<comparison bucket>` | A general purpose bucket used as the source of a server-side copy, in the same Region as the access point | You prepare it |

### Specifying the access point

Specify the access point by putting the alias or the ARN where the bucket name goes ([Referencing access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/referencing-access-points-for-fsxn.html)). The alias was confirmed with both `aws s3` and `aws s3api`, and the ARN with `aws s3` and `aws s3api list-objects-v2`.

```bash
# Put the alias where the bucket name goes
aws s3 ls s3://<alias>/
aws s3 cp ./mydoc.txt s3://<alias>/<prefix>/mydoc.txt
aws s3 cp s3://<alias>/<prefix>/mydoc.txt ./mydoc.copy.txt
aws s3 sync ./local-dir s3://<alias>/<prefix>/
aws s3 rm s3://<alias>/<prefix>/mydoc.txt
aws s3api list-objects-v2 --bucket <alias> --max-keys 1
aws s3api put-object --bucket <alias> --key <prefix>/mydoc.txt --body ./mydoc.txt

# Specify by ARN
aws s3 cp ./mydoc.txt s3://<access point ARN>/<prefix>/mydoc.txt
aws s3api list-objects-v2 --bucket <access point ARN> --max-keys 1
```

### Specifying a server-side copy

For a copy from a bucket to an access point, give the alias as the destination.

```bash
aws s3 cp s3://<comparison bucket>/<key> s3://<alias>/<prefix>/<key>
aws s3api copy-object --bucket <alias> --key <prefix>/<key> --copy-source <comparison bucket>/<key>
```

In the 256 MiB copy, `aws s3 cp` issued `UploadPartCopy` 32 times and the client sent and received 236,963 bytes (2.38.0). `aws s3api copy-object` issued one `CopyObject` and the client sent and received 26,740 bytes. The difference when the source is larger than 5 GiB is in "Known constraints".

## Verification steps

A check that takes a few minutes, when you already have an access point and a client that can connect to it.

```bash
aws s3api list-objects-v2 --bucket <alias> --max-keys 1
echo hello > ./check.txt
aws s3 cp ./check.txt s3://<alias>/<prefix>/check.txt
aws s3 cp s3://<alias>/<prefix>/check.txt ./check.copy.txt
sha256sum ./check.txt ./check.copy.txt
aws s3 rm s3://<alias>/<prefix>/check.txt
```

- Line 1: it succeeds and returns a listing of objects or an empty response. If it fails here, find the cause before running the rest.
- Line 5: if the two hashes match, the downloaded file is the same as the original (on macOS, use `shasum -a 256`).
- When it fails, the records show two causes of `AccessDenied`: calling a VPC-origin access point from outside the VPC (2026-11-27), and a file system user without permission on the destination directory ([2026-12-06 record](../../../benchmarks/records/2026-12-06-overwrite-permission-pcuser.en.md)).
- As a control, run the same operation against a general purpose S3 bucket and confirm it succeeds. That separates a failure specific to the access point from a general one.

The [runbook for the hands-on checks](../../../benchmarks/stage3-runbook.en.md) (`stage3-runbook.md`) is the procedure that creates a test volume and access point. You do not need it for the check above.

## Known constraints

- The constraints on the access point side (conditional writes, versioning, the upload size limit and so on) are in the constraints note of the Adoption-Playbook.
- Do not use `aws s3 cp --no-overwrite` when uploading a local file to an access point. It failed with `NotImplemented` (a 1 MiB single `PutObject`; 2.38.0 on 2026-11-24, 2.43.2 on 2026-12-05, once each).
  - Basis: AWS CLI sends `If-None-Match: *` (confirmed with `--debug`), and the access point does not support conditional writes. The AWS CLI documentation does not say how this option works.
  - Result on a general purpose bucket: it returned HTTP 412, and AWS CLI skipped the existing key and exited with code 0 (2.43.2, once).
  - Alternative: to avoid overwriting, s5cmd `cp -n` did not fail against the access point and skipped the existing keys ([s5cmd](../s5cmd/README.en.md), once).
- Before you try `--no-overwrite` on a file larger than 8 MiB, prepare the way to clean up incomplete uploads ("Cleanup and rollback").
  - Basis: above 8 MiB, AWS CLI uploads in multipart. In a check against a pretend S3 endpoint set up on a local machine without connecting to AWS (the "mock endpoint"), `If-None-Match: *` was attached only to the final `CompleteMultipartUpload`, and not to `CreateMultipartUpload` or the part requests (20 MiB, AWS CLI 2.38.3, 2026-12-24). The AWS documentation says conditional writes can be used with `PutObject` and `CompleteMultipartUpload`. So I think it can fail after all the parts are sent and leave an incomplete upload.
  - Measured: `--no-overwrite` with a 20 MiB file (AWS CLI 2.38.0; the transfer client resolved to `crt` automatically) succeeded in three `UploadPart` calls and then `CompleteMultipartUpload` failed with `NotImplemented`, for both an existing key and a new key. No incomplete upload remained, and the existing file was unchanged (2026-12-25, once each, [record](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.en.md)). The Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) shows where records of multipart behavior are. Copies from an access point to a bucket, downloads, `mv` and `sync` were not measured either (reason: out of scope; the record only checks success or failure).
- When the source is larger than 5 GiB, use `aws s3 cp`, not `aws s3api copy-object`. `aws s3api copy-object` failed with `InvalidRequest`, and `aws s3 cp` switched to a multipart copy and succeeded (6 GiB, both directions, once each; [2026-12-06 record](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md)). However, in the 2027-01-01 re-run, copying with an access point as the source returned `AccessDenied` with both `aws s3api copy-object` and `aws s3 cp` (once each; [record](../../../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.en.md)). Try it once before you rely on it. The Adoption-Playbook also measured the same 5 GiB boundary once each on 2026-11-24 ([server-side copy note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md), in Japanese; the [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) shows where records of the boundary are).
- To reduce the extra API calls in a server-side copy, add `--copy-props none`. `HeadObject` still remains. The `GetObjectTagging` call disappeared with it (256 MiB copy, 2026-11-24, once). The AWS CLI documentation describes `none` as the setting that adds no calls beyond those the copy needs. Whether the remaining `HeadObject` is a call the copy needs was not confirmed.
- Do not add `--storage-class` when uploading to an access point with `aws s3 cp`. `aws s3 cp` in AWS CLI 2.38.3 did not accept `--storage-class FSX_ONTAP`, while `aws s3api put-object` accepted and sent it (2026-12-24, mock endpoint). The access point accepted no storage class and `FSX_ONTAP`, and rejected `STANDARD` with `InvalidStorageClass` (`aws s3api put-object`, 2026-12-06). An upload with `aws s3 cp` and no storage class succeeded.
- To check the number of parts of a 64 MiB upload, use 2.38.0. A 64 MiB upload was multipart (8 parts) in 2.38.0. In 2.43.2 the transfer client resolved to `crt` automatically, and the number of parts could not be read from the log (not measured; reason: out of scope. The [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) shows where records of the multipart boundary are).
- List and abort incomplete multipart uploads on a schedule ("Cleanup and rollback"). Access points do not support S3 Lifecycle, so they are not aborted automatically.
- Not measured: AWS CLI 2.39.0 to 2.42.x and 2.44.x (reason: out of scope; the goal was to check success or failure), the client-side behavior when an upload in progress is aborted (reason: out of scope), and when the space comes back after an abort (reason: technically difficult; on a shared file system, other writes move the usage by a large amount).

## How to choose

| Item | Content |
|---|---|
| Suited to | Scripts and batch jobs. `--debug` shows which API was issued, so it also suits checking a server-side copy |
| Constraints | `--no-overwrite` fails with `NotImplemented`. `aws s3api copy-object` fails when the source is larger than 5 GiB. Cleaning up incomplete uploads is your job |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

Nothing remains on the client. If a transfer fails partway, an incomplete multipart upload remains on the access point, and its parts count toward the file system's usage (they do not appear in the volume's usage; [Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)).

### Listing and aborting incomplete uploads

[abort-incomplete-uploads.sh](abort-incomplete-uploads.sh) lists the uploads that started before a given time, and aborts them only when you add `--apply`. The script runs under bash and uses `aws` (AWS CLI) and `date`. Run it from the root of a working directory made with `git clone` of this repository. If you take only the script file, read the path as `./abort-incomplete-uploads.sh`.

```bash
# List only (nothing is aborted)
patterns/ingest/aws-cli/abort-incomplete-uploads.sh --alias <alias> --older-than-hours 24
# After checking the list, abort with the same condition
patterns/ingest/aws-cli/abort-incomplete-uploads.sh --alias <alias> --older-than-hours 24 --apply
```

| Argument | Meaning | Default |
|---|---|---|
| `--alias` | The access point alias (required) | None |
| `--older-than-hours` | Target uploads that started more than this many hours ago (an integer) | 24 |
| `--prefix` | The first part of the keys to target | Not set (everything) |
| `--apply` | Aborts only when given. Without it, the script only lists | Not given |

- Output: a listing prints `would-abort`, and an abort prints `aborted` or `failed`, each with the key, the upload ID and the start time. The counts go to standard error. The exit code is 0 when done, 1 when an AWS call failed or some abort failed, and 2 for bad arguments.
- IAM permissions: the role that runs it needs `s3:ListBucketMultipartUploads` (on the access point ARN) and `s3:AbortMultipartUpload` (on `<access point ARN>/object/*`) (the permissions table in [Uploading and copying objects using multipart upload](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html)).
- An abort cannot be undone. No more parts can be uploaded with the aborted upload ID. Parts that are in flight can still succeed after the abort, so freeing the space can take more than one abort ([AbortMultipartUpload](https://docs.aws.amazon.com/AmazonS3/latest/API/API_AbortMultipartUpload.html)).
- Set `--older-than-hours` longer than the longest upload in your own transfers. The script selects by start time only and does not tell an upload in progress from an abandoned one, so an upload in progress can be a target. 24 is the default and has no evidence behind it.
- What was checked: with two abandoned uploads that had one 5 MiB part each, `--older-than-hours 24` listed 0, `0` listed 2, `--apply` aborted 2, and the listing after the abort was 0 (2026-12-21, once each).
- When the space comes back after an abort was not measured (reason: technically difficult).

### Undoing an overwrite or a delete

`aws s3 cp`, `sync` and `rm` overwrite or delete an existing key without asking. The first time you run one, add `--dryrun` and check the list of operations it would perform. The AWS CLI documentation describes `--dryrun` as displaying the operations the command would perform without running them ([cp reference](https://docs.aws.amazon.com/cli/latest/reference/s3/cp.html), read on 2026-12-24). I did not measure its output against an access point (reason: out of scope).

Access points do not support S3 versioning, so S3 cannot undo them. Whether a volume Snapshot can undo them was not measured in this repository (reason: out of scope).

To remove the volume and access point created for a test, follow the cleanup in the [runbook for the hands-on checks](../../../benchmarks/stage3-runbook.en.md).

## Confirmation level and sources

The environment was a UNIX security style volume on a first-generation single-AZ FSx for ONTAP file system in ap-northeast-1, an access point with VPC origin and file system user `root`, and an EC2 instance (Amazon Linux 2023) in the same subnet. Each operation was run once.

| Item | Level | Source |
|---|---|---|
| Published versions | `D` | [AWS CLI tags](https://github.com/aws/aws-cli/tags). On 2026-12-24 the latest stable tag was 2.44.8 (2.43.2 on 2026-12-04, 2.42.2 on 2026-11-24) |
| Measured versions | `M` | 2.38.0 ([2026-11-24 record](../../../benchmarks/records/2026-11-24-client-tools-stage3.en.md)), 2.43.2 ([2026-12-05 record](../../../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)), 2.38.3 (mock endpoint only). 2.39.0 to 2.42.x and 2.44.x were not measured |
| Specifying alias and ARN, setup steps, verification steps | `D` and `M` | The AWS documents cited in "Setup steps" and the two records above. Objects of 1 MiB, 64 MiB and 256 MiB |
| `--no-overwrite` (failure) | `M` | The two records above, [2026-12-24 request check](../../../benchmarks/records/2026-12-24-client-request-check.en.md) |
| Source larger than 5 GiB | `M` | [2026-11-27 record](../../../benchmarks/records/2026-11-27-client-tools-additional.en.md), [2026-12-06 record](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md) (6 GiB). The Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) also shows where records are |
| Cleaning up incomplete uploads | `M` | [2026-12-21 record](../../../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.en.md) |
