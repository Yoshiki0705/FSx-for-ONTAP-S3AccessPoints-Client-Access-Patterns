# Mountpoint for Amazon S3: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: File operation behavior is confirmed from the official documents (`D`, 2026-12-24). Behavior with access points of Amazon FSx for NetApp ONTAP (FSx for ONTAP below) was measured once per operation from a Linux EC2 instance (`M`). `M` means I ran it myself, `D` means an official document says so, and `C` means neither (see the [legend](../../../docs/compatibility-matrix.en.md)).
>
> **Results** (Mountpoint 1.24.0 on 2026-11-24, 1.25.0 on 2026-12-06, once each):
>
> - Mount: It mounted with both the alias and the ARN. The success or failure matched a mount of an S3 general purpose bucket in the same measurement (20 probes for 1.25.0, [record](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md#mountpoint-1250)).
> - Default flags: only creating new files and reading succeeded. Overwrite, append and delete failed with `Operation not permitted`.
> - `--allow-overwrite --allow-delete`: overwrite and delete succeeded. Rename (`Function not implemented`) and append (`Operation not permitted`) failed even with those two flags.
> - Reading a file written over NFS through a Mountpoint 1.26.0 `--read-only` mount was measured once (the SHA-256 of 8 MiB matched; [record](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.en.md)). SMB was not measured. The documents do not say whether an FSx for ONTAP access point is supported by Mountpoint.

## Overview and target use cases

A client that lets applications handle S3 objects with file operations such as `open` and `read`. FSx for ONTAP data has three paths: mounting through S3 Access Points, tools that use the S3 API directly, and a direct NFS or SMB mount. The comparison is in [Mountpoint for Amazon S3 and S3 Access Points: choosing between them](../../../docs/mountpoint-vs-s3-access-points.en.md).

The intended use is Linux compute set up to read S3 with an IAM role that reads volume data written from the NAS side (NFS or SMB clients). Of this use, reading a file written over NFS was measured once with a Mountpoint 1.26.0 `--read-only` mount ([record](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.en.md)); SMB was not measured. On 2026-12-06 I found no official AWS or Mountpoint document that describes this use for FSx for ONTAP (the places I searched are listed in the [basis](../../../docs/mountpoint-vs-s3-access-points.en.md#is-there-a-basis-for-using-mountpoint-on-fsx-for-ontap-data)). If an app that uses file paths can use NFS or SMB, mounting the volume over NFS or SMB avoids Mountpoint's write constraints. If the primary copy of the data is in an S3 general purpose bucket, mount that bucket with Mountpoint.

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [S3 Access Points constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) in the Playbook (FSx-for-ONTAP-Adoption-Playbook, the parent index of this repository, which holds the S3 Access Points specification and limits). They are not copied into this page.

Install Mountpoint on Linux. On Amazon Linux 2023 it is `sudo dnf install mount-s3` ([Mountpoint README](https://github.com/awslabs/mountpoint-s3/blob/main/README.md), read on 2026-12-24). I measured only on an Amazon Linux 2023 EC2 instance and did not measure other operating systems (reason: out of scope; the record's purpose is to check success or failure). The minimum permissions for the role that runs Mountpoint are in "Required IAM permissions" below.

## Required IAM permissions

The Mountpoint documentation (the "IAM permissions" section of [CONFIGURATION.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md), read on 2026-12-24) lists these permissions for an S3 general purpose bucket.

| Operation | Required permissions |
|---|---|
| Mounting and listing | `s3:ListBucket` |
| Reading files | `s3:GetObject` |
| Writing new files (on by default) | `s3:PutObject`, `s3:AbortMultipartUpload` |
| Deleting (when `--allow-delete` is set) | `s3:DeleteObject` |

For read-only use, `s3:ListBucket` and `s3:GetObject` are enough. Objects encrypted with SSE-KMS also need KMS permissions (`kms:Decrypt`, and `kms:GenerateDataKey` for writes).

For an access point, follow the form in the AWS documentation ([IAM policies for access points](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-points-policies.html), read on 2026-12-24): the resource of `s3:ListBucket` is the access point ARN, and the resource of the object permissions is `<access point ARN>/object/*`. No record removes these permissions one at a time on an FSx for ONTAP access point to confirm that this reading of the table is the minimum (reason: time; the measurement role had the broader permissions shared by all tools, in [stage3-instance-policy.json](../../../benchmarks/stage3-instance-policy.json)). Even when these IAM checks pass, the final decision is made by the permissions of the file system user set on the access point (see "Architecture and flow" below).

When you mount only a prefix, restrict `s3:ListBucket` with the `s3:prefix` condition key, not with `Resource` (Mountpoint documentation). I did not measure this against an access point (reason: out of scope).

According to the Mountpoint documentation, Mountpoint does not support IAM Identity Center (SSO) authentication. Use short-term credentials such as an EC2 instance role.

## Architecture and flow

Mountpoint translates file operations into S3 API calls. After the S3 IAM decision, the permissions of the file system user set on the access point decide ([FSx for ONTAP User Guide](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/s3-ap-manage-access-fsxn.html), read on 2026-11-24). A new file cannot be read until the process that wrote it calls `close` ([SEMANTICS.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/SEMANTICS.md), read on 2026-12-24).

## Setup steps

The Mountpoint documents say an access point of an S3 general purpose bucket can be given by ARN or alias ([CONFIGURATION.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md), read on 2026-12-24). The documents do not say whether the alias of an FSx for ONTAP access point (`-ext-s3alias`) can be given in this form. On 2026-11-24 it mounted with both the alias and the ARN ([record](../../../benchmarks/records/2026-11-24-client-tools-stage3.en.md)). The measurement passed `--region` and collected logs with `--debug --log-directory` ([measurement script](../../../benchmarks/scripts/stage3-measure.sh)).

| Value | Meaning | How to get it |
|---|---|---|
| `<alias>` | The access point alias (of the form `<name>-<metadata>-ext-s3alias`) | `aws fsx describe-s3-access-point-attachments --region <region> --names <access point name> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text` (the same command as the "Values to replace" table of the [AWS CLI pattern](../../ingest/aws-cli/README.en.md)) |
| `<region>` | The Region of the access point; I measured `ap-northeast-1` | The FSx for ONTAP console, or what you specified when you created the file system |
| `<access-point-name>` | The name you gave the access point when you created it | The value you chose. If you forgot it, the `Name` in the output of the same `aws fsx describe-s3-access-point-attachments` |
| `<account-id>` | The 12-digit ID of the AWS account that owns the access point | `aws sts get-caller-identity --query Account --output text` (if you created the access point in your own account) |
| `/path/to/mount` | The mount point directory | Create an empty directory first with `mkdir -p`. The Mountpoint documentation says "the directory you want to mount to" and does not mention creating it. I did not check whether `mount-s3` creates it |

You can also get the ARN with `aws fsx describe-s3-access-point-attachments`, by setting `--query` to `S3AccessPointAttachments[0].S3AccessPoint.ResourceARN`.

```bash
# Default flags (create new files and read only). Give the alias
mount-s3 <alias> /path/to/mount --region <region>
# Give the access point ARN
mount-s3 arn:aws:s3:<region>:<account-id>:accesspoint/<access-point-name> /path/to/mount --region <region>
# Allow overwrite and delete
mount-s3 <alias> /path/to/mount --region <region> --allow-overwrite --allow-delete
# Use for reading only (forbid every change to S3)
mount-s3 <alias> /path/to/mount --region <region> --read-only
# Investigate a failure. Write logs to the --log-directory directory
mount-s3 <alias> /path/to/mount --region <region> --debug --log-directory /path/to/logs
```

For reading only, add `--read-only`. The Mountpoint documentation describes this flag as forbidding every change to S3 through the mount ([CONFIGURATION.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md), read on 2026-12-24). I did not measure a failed write on a mount with `--read-only` (reason: out of scope).

## Verification steps

On your own access point, check in this order. The operations in steps 2 to 5 (`ls`, `cp`, `sha256sum`, `mv`, `rm`) are the same as the record's items.

1. Control (operate the same access point without Mountpoint and confirm that it succeeds): `aws s3api list-objects-v2 --bucket <alias> --max-keys 1` succeeds. If it fails, check the IAM permissions, the access point's network origin (an access point with VPC origin is used from a client inside the VPC), and the spelling of the alias.
2. Mount with the default flags, and `ls /path/to/mount` succeeds. If the mount fails, look at the `mount-s3` error and the `--debug --log-directory` log.
3. Create a 1 MiB file with `head -c 1048576 /dev/urandom > ./1m.bin`. `cp ./1m.bin /path/to/mount/check.bin` and `sha256sum /path/to/mount/check.bin` succeed, and the hash matches the original file.
4. Running `cp` again to the same name (an overwrite) fails with `Operation not permitted`, and `mv /path/to/mount/check.bin /path/to/mount/renamed.bin` fails with `Function not implemented`.
5. Unmount with `umount /path/to/mount`, mount again with `--allow-overwrite --allow-delete`, and the overwrite and `rm /path/to/mount/check.bin` succeed.

If the results of steps 3 to 5 match the record, your setup behaves as in the record's conditions. If they differ, keep the output of `mount-s3 --version` and the full error. If you stop before step 5, `check.bin` remains on the access point. Delete it with `--allow-delete`, or with `aws s3 rm s3://<alias>/check.bin`.

## Known constraints

What each flag does and does not allow is as follows. The measurements are with 1.24.0 (2026-11-24) and 1.25.0 (2026-12-06), once each.

- Default flags: only creating new files and reading are allowed. Overwrite, append and delete fail with `Operation not permitted`.
- `--allow-overwrite`: allows overwriting an existing file. In the Mountpoint documents, the existing file must be opened with `O_TRUNC` and written sequentially from the start. With `--allow-delete`, overwriting with a 64 MiB file succeeded.
- `--allow-delete`: allows `rm`. In the Mountpoint documents, a delete is applied to the object immediately. With `--allow-overwrite`, `rm` succeeded.
- Rename: failed with `Function not implemented` even with the two measured flags. The 1.25.0 log shows the service returning HTTP 501 `NotImplemented` to the rename request. The Mountpoint documents say rename applies only to S3 Express One Zone objects. I did not measure on S3 Express One Zone (reason: a product out of scope).
- Append: failed with `Operation not permitted` even with the two measured flags. The Mountpoint documents say append applies only to S3 Express One Zone directory buckets in an Availability Zone, and also needs `--incremental-upload`. No measurement used `--incremental-upload` (reason: a product out of scope).
- `mkdir` succeeded on the mount with the default flags, and failed on the mount with `--allow-overwrite --allow-delete` when a prefix of the same name already existed.
  - Basis: in the Mountpoint documents it is a local operation that changes nothing in S3, and it is not visible to other clients until a file is written and uploaded.
  - Observation: on the mount with the default flags, `mkdir` and a write under it succeeded (1.24.0). On the mount with the flags, `mkdir` failed (the exit code was 1 in both 1.24.0 and 1.25.0). The 1.25.0 message was `File exists`: the preceding default-flag mount had written a file under a directory of the same name, so the key prefix already existed (the general purpose bucket mount behaved the same; see the addendum to the [record](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md)). The mount that succeeded used the default flags, and the one that failed used the flags with a same-named prefix already present, so this is not a difference between versions.
  - Not measured: the 1.24.0 message (the log was not kept, so I could not confirm it).
- A file written over NFS could be read through a Mountpoint 1.26.0 `--read-only` mount (the SHA-256 of 8 MiB matched). A file written later appeared 2 seconds later, and a write failed with `Read-only file system` (once, [record](../../../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.en.md)). SMB was not measured.
  - Basis: in the Mountpoint documents, by default a new object created by another client is visible immediately. If another client changes an existing object, `stat` can return stale information for up to 1 second (the default). With caching enabled, what you see can be stale for up to `--metadata-ttl` (default 1 minute) (SEMANTICS.md, read on 2026-12-24).
  - Not measured: these statements are about S3 general purpose buckets, and I did not check whether they apply to files written over NFS (reason: out of scope).
- Preventing overwrite: even without `--allow-overwrite`, if another client creates the same key between the check before creating a new file and the completion of the write, Mountpoint replaces it (Mountpoint documents).
- File owner and permissions: in the Mountpoint documents, by default only the local user that mounted it can read. To allow other users, add `--allow-other`. After mounting, the owner and permissions cannot be changed with `chmod` or `chown`; set them with `--uid`, `--gid`, `--file-mode` and `--dir-mode`. This check is a separate layer from the permissions of the access point's file system user. I did not measure this combination (reason: out of scope).
- The constraints on the access point side are in the Playbook.
- The Mountpoint README says it is designed for Amazon S3. It may work on other storage services with S3-like APIs, but those uses are not supported. It does not say whether FSx for ONTAP access points fall under this.

The basis for rename and append failing is the measurements of 2026-11-24 and 2026-12-06 above and the Mountpoint documents ([SEMANTICS.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/SEMANTICS.md) and [CONFIGURATION.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md), the relevant sections read on 2026-12-24). The comparison between 1.24.0 and 1.25.0 goes only as far as the exit codes of the 42 `mp-` items being the same (addendum to the [record](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md)).

## How to choose

| Item | Content |
|---|---|
| Suited to | For Mountpoint in general, applications that mostly read large objects, and writing new files sequentially from one client. No official document was found for using it on FSx for ONTAP access points ([basis](../../../docs/mountpoint-vs-s3-access-points.en.md#is-there-a-basis-for-using-mountpoint-on-fsx-for-ontap-data)) |
| Constraints | The documents do not say whether it is supported. Rename and append failed, the same as on a general purpose bucket, even with `--allow-overwrite --allow-delete` (2026-11-24, 2026-12-06) |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

Before unmounting, `close` any file that is still being written. When the process that wrote a file calls `close`, the upload normally completes. For an empty file, or when a different process closes it, it completes asynchronously (SEMANTICS.md). To confirm that an upload succeeded, call `fsync` before `close`. If `fsync` returns an error, the file may not have been uploaded (SEMANTICS.md). Then unmount with `umount /path/to/mount` (it may need `sudo`; Mountpoint README).

An `rm` with `--allow-delete` deletes the object immediately. FSx for ONTAP access points do not support S3 object versioning ([Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html), read on 2026-12-24), so a delete cannot be undone on the S3 side. Whether a volume snapshot can restore it is not measured in this repository (reason: out of scope).

The access point and the bucket created for the real-environment check are deleted with the cleanup script in the [real-environment runbook](../../../benchmarks/stage3-runbook.en.md).

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| Published version and measured versions | `D` | [Mountpoint releases](https://github.com/awslabs/mountpoint-s3/releases). On 2026-12-24 the latest was 1.26.0 (published 2026-12-10); on 2026-12-04 it was 1.25.0. The measured versions are 1.24.0 and 1.25.0; 1.26.0 was not measured |
| File operation behavior | `D` | [SEMANTICS.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/SEMANTICS.md), [CONFIGURATION.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md), 2026-12-24 |
| Setup steps | `M` | [2026-11-24 record](../../../benchmarks/records/2026-11-24-client-tools-stage3.en.md), [2026-12-06 record](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md) |
| Verification steps | `M` | [2026-11-24 record](../../../benchmarks/records/2026-11-24-client-tools-stage3.en.md), [2026-12-06 record](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md) |
