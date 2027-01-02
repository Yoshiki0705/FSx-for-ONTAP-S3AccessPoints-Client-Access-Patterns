# s5cmd: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: `M` means the step was run on real hardware in this repository and the result was recorded (not necessarily a success). `D` means the official documents say so. `C` means neither ([legend](../../../docs/compatibility-matrix.en.md)).
>
> **Result**: s5cmd 2.3.0 accepted an Amazon FSx for NetApp ONTAP (FSx for ONTAP) access point alias in the bucket-name position without `--endpoint-url`; `cp`, download and `rm` succeeded, and the hash of a 64 MiB file matched (2026-11-24, once each). Ingesting 5,000 files of 4 KiB and 20 files of 64 MiB also succeeded, and the count and SHA-256 matched the originals when read over NFS (2026-12-06). What failed is an S3-to-S3 copy whose source is larger than 5 GiB (6 GiB, `InvalidRequest`).
>
> **First run**: run the seven lines of "Verification steps" below, replacing `<alias>` and `<prefix>`, and with the environment variable `AWS_REGION` set to the Region of the access point. The command that gets the alias is in the "Values to replace" table. Do not set `--endpoint-url` or the environment variable `S3_ENDPOINT_URL`.

## Overview and target use cases

Use `s5cmd` for highly parallel bulk downloads, uploads, and S3-to-S3 copies. The targets are ingesting many files onto the volume (5,000 files were checked) and server-side copy between a bucket and an access point ([server-side copy](../../../docs/server-side-copy.en.md)).

## Prerequisites

- The specification and limits of access points are in the [constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) of the Adoption-Playbook (the index above this repository). They are not copied into this page. The tool version and the sources are in the [tool fact check](../../../docs/tool-facts.en.md).
- The prerequisites for network origin, IAM and the file system user are the same as "Prerequisites" in the [AWS CLI pattern](../aws-cli/README.en.md). The measurements used the EC2 instance role.
- Specifying the Region differs from AWS CLI. s5cmd decides the Region in this order: the `--source-region` or `--destination-region` flag of `cp`, the environment variable `AWS_REGION`, the Region in the AWS profile, auto-detection from the bucket's Region (`HeadBucket`), and `us-east-1` ("Region detection" in the s5cmd [README](https://github.com/peak/s5cmd/blob/master/README.md), read on 2026-12-24). `AWS_DEFAULT_REGION`, which the "Prerequisites" of the AWS CLI pattern lists, is not in that order. When you use it against the Region of the access point, set `AWS_REGION=<region>` or set the Region in the profile. I did not record which of these decided the Region during the measurements.

## Architecture and flow

`s5cmd` connects to the S3 endpoint over HTTPS through the AWS SDK. The README says it verifies upload integrity with `Content-MD5` and `X-Amz-Content-Sha256` ([README](https://github.com/peak/s5cmd/blob/master/README.md), read on 2026-11-24). FSx for ONTAP access points do not store checksums ([Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)). The upload was accepted with those headers attached, and the hash of the downloaded 64 MiB file matched the original (2026-11-24). How the access point validated them on the server side was not confirmed.

## Setup steps

### Values to replace

| Value | Meaning | How to get it |
|---|---|---|
| `<alias>` | The access point alias (of the form `<name>-<metadata>-ext-s3alias`) | `aws fsx describe-s3-access-point-attachments --region <region> --names <access point name> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text` (`<region>` and `<access point name>` are the values you used when you created it; the same command as the "Values to replace" table in the [AWS CLI pattern](../aws-cli/README.en.md)) |
| `<region>` | The Region of the access point; I measured `ap-northeast-1` | The FSx for ONTAP console, or what you specified when you created the file system |
| `<prefix>` | The first part of the key, which maps to a directory in the volume | You decide |

### Passing the alias

s5cmd accepted the alias in the bucket-name position. S3 Access Points accept only virtual-hosted-style requests ([Referencing access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/referencing-access-points-for-fsxn.html)). The README says that specifying `--endpoint-url` makes requests path-style, and against the mock endpoint on 2026-12-24 (a pretend S3 endpoint set up on a local machine without connecting to AWS; only the requests the client sends were checked, and FSx for ONTAP responses were not reproduced) the requests were path-style when an endpoint with a host name was given. v2.3.0 has no option to switch back to virtual-hosted style (`--use-path-style` was an undefined flag). So do not add `--endpoint-url`. The README says the environment variable `S3_ENDPOINT_URL` also sets the endpoint, so do not set it either. If your shell sets `S3_ENDPOINT_URL` for another S3-compatible storage, unset it before you run s5cmd. The result on real hardware with it was not measured (reason: out of scope).

```bash
s5cmd ls s3://<alias>/<prefix>/
# Quote wildcards so that shells such as zsh do not expand them
s5cmd cp './local-dir/*' s3://<alias>/<prefix>/
# Do not overwrite existing keys
s5cmd cp -n './local-dir/*' s3://<alias>/<prefix>/
s5cmd cp s3://<alias>/<prefix>/mydoc.txt ./mydoc.copy.txt
s5cmd rm 's3://<alias>/<prefix>/mydoc-*'
```

`cp` without `-n` overwrites existing keys without asking.

### Not overwriting existing keys

Add `cp -n` (`--no-clobber`) to an upload that must not overwrite existing keys. `cp -n` skipped existing keys when uploading from a local directory to the access point. After sending 5,000 files of 4 KiB, running the same `cp` again with `-n` transferred 0 files, produced 0 errors and exited with code 0 (2026-12-06, once). No line says that files were skipped. Against the mock endpoint, s5cmd 2.3.0 issued a `HeadObject` before the `PutObject` and sent no `PUT` when the key existed (2026-12-24). It does not send `If-None-Match`. The check and the write are separate requests, so if another client creates the same key between them, the write can overwrite it. No test raced two clients (reason: out of scope). `-n` when downloading from the access point to local was not measured (reason: out of scope). The README example shows an error when downloading from S3 to a local file that already exists.

## Verification steps

A check that takes a few minutes, when you already have an access point and a client that can connect to it.

```bash
aws s3api list-objects-v2 --bucket <alias> --max-keys 1
s5cmd ls s3://<alias>/
echo hello > ./check.txt
s5cmd cp ./check.txt s3://<alias>/<prefix>/check.txt
s5cmd cp s3://<alias>/<prefix>/check.txt ./check.copy.txt
sha256sum ./check.txt ./check.copy.txt
s5cmd rm s3://<alias>/<prefix>/check.txt
```

- Line 1 (control): list the same alias with AWS CLI and confirm it succeeds. If it fails here, check IAM, the network origin and the spelling of the alias, not s5cmd.
- Line 2: `ls` on an empty prefix exits with code 1 and `no object found` (the same for a general purpose bucket). It does not always mean an access failure.
- Line 6: if the two hashes match, the downloaded file is the same as the original (on macOS, use `shasum -a 256`).

## Known constraints

- The constraints on the access point side are in the constraints note of the Adoption-Playbook.
- For an S3-to-S3 copy whose source is larger than 5 GiB, use `aws s3 cp` or `rclone copyto`. s5cmd failed with `InvalidRequest`.
  - Observation: an s5cmd S3-to-S3 copy issues one `CopyObject`, and failed when the source was larger than 5 GiB (5,368,709,120 bytes) (6 GiB, both directions, once each: bucket to access point on 2026-11-30, access point to bucket on 2026-12-06. The access-point-as-source direction returned `AccessDenied` when re-run with the AWS CLI on 2027-01-01 (not re-run with s5cmd; [record](../../../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.en.md)); CloudTrail data events showed one `CopyObject`). A 6 GiB copy succeeded with `aws s3 cp` or `rclone copyto` ([server-side copy](../../../docs/server-side-copy.en.md)).
  - Basis: the s5cmd README says copies larger than 5GB are not supported.
  - Not measured: copies near exactly 5 GiB (reason: out of scope). The Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) shows where records of the 5 GiB boundary are.
- A `cp` of a 256 MiB object from a bucket to the access point finished with 27,340 bytes sent and received by the client (the data did not pass through the client). The log shows no API name, so which API was issued was judged only from the byte count and the hash.
- Before a large ingest, check in your own environment which concurrency suits the throughput capacity of the file system.
  - Observation ([2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md)): 5,000 files of 4 KiB and 20 files of 64 MiB were ingested with `cp`, with exit code 0 and no error output. Seen over NFS, the owner was `root:daemon` and the mode was 644. Running `cp` again on the same 5,000 files overwrote them without errors. The concurrency was the default (the global worker count `--numworkers` is 256 and the number of parts per file `cp --concurrency` is 5, per the README).
  - Not measured: changing the concurrency, and a file system with a lower throughput capacity (reason: out of scope; performance is outside what the records cover).
- A file whose contents changed at the source is not updated by `-n`.
- Not measured: the real-hardware result with `--endpoint-url`, `s5cmd sync`, and copies near exactly 5 GiB (all reason: out of scope; the Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) shows where records of the 5 GiB boundary are).

## How to choose

| Item | Content |
|---|---|
| Suited to | Highly parallel bulk transfers. Ingesting many files. Checking S3-to-S3 copy |
| Constraints | An S3-to-S3 copy with a source larger than 5 GiB fails with `InvalidRequest`. Adding `--endpoint-url` makes requests path-style, so do not add it (the real-hardware result with it was not measured). The existence check of `-n` is a request separate from the write |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

- Nothing remains on the client.
- Before `cp` and `rm`, check the list of operations with `s5cmd --dry-run <command>`. The s5cmd README describes `--dry-run` as a flag that displays operations without carrying them out, usable with any operation that has a side effect (`cp`, `mv`, `rm`, `mb` and so on) ([README](https://github.com/peak/s5cmd/blob/master/README.md), read on 2026-12-24). I did not measure its output against an access point (reason: out of scope).
- Whether a failed transfer leaves an incomplete multipart upload was not measured (reason: out of scope; the Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) shows where records of multipart behavior are). If one remains, list and abort it with the script in the [AWS CLI pattern](../aws-cli/README.en.md).
- Files overwritten by `cp` and files removed by `rm` cannot be restored on the S3 side, because access points do not support S3 versioning. Whether a volume Snapshot can restore them was not measured in this repository (reason: out of scope).
- To remove the volume and access point created for a test, follow the cleanup in the [runbook for the hands-on checks](../../../benchmarks/stage3-runbook.en.md).

## Confirmation level and sources

The environment was a UNIX security style volume on a first-generation single-AZ FSx for ONTAP file system in ap-northeast-1, an access point with VPC origin and file system user `root`, and an EC2 instance (Amazon Linux 2023) in the same subnet. Each operation was run once.

| Item | Level | Source |
|---|---|---|
| Published versions | `D` | [s5cmd releases](https://github.com/peak/s5cmd/releases). On 2026-12-24 v2.3.0 (published 2024-12-16) was the latest, the same as the measured version |
| S3-to-S3 copy, `--endpoint-url` and `--no-clobber` statements | `D` | [README](https://github.com/peak/s5cmd/blob/master/README.md), 2026-11-24 and 2026-12-24 |
| Measured versions | `M` | 2.3.0 (real hardware; on 2026-12-24 the binary of the same release against a mock endpoint) |
| Setup steps and verification steps | `M` | [2026-11-24 record](../../../benchmarks/records/2026-11-24-client-tools-stage3.en.md) (1 MiB, 64 MiB, 256 MiB), [2026-11-30 record](../../../benchmarks/records/2026-11-30-client-tools-followup.en.md) (6 GiB) |
| Ingesting many files, `cp -n` | `M` | [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md), [2026-12-24 request check](../../../benchmarks/records/2026-12-24-client-request-check.en.md) |
