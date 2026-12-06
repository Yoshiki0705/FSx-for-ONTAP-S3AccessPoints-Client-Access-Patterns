# Mountpoint for Amazon S3: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: The version and the file operation behavior are confirmed from the official documents (`D`, 2026-11-24). The documents do not say whether an FSx for ONTAP access point can be mounted. Measured (2026-11-24, once): It mounted with both alias and ARN. New writes, reads, overwrite and delete (with the flags), rename and append gave the same results as a mount of an ordinary bucket in the same run. With 1.25.0, the success or failure of 20 probes also matched the bucket mount ([2026-12-06 record](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md#mountpoint-1250)).

## Overview and target use cases

A client that lets applications handle S3 objects with file operations such as `open` and `read`. FSx for ONTAP data has three paths: mounting through S3 Access Points, tools that use the S3 API directly, and a direct NFS or SMB mount. The comparison is in [Mountpoint for Amazon S3 and S3 Access Points: choosing between them](../../../docs/mountpoint-vs-s3-access-points.en.md).

This page covers Linux compute set up to read S3 with an IAM role that needs to read volume data produced on the NAS side. No public material describes this use for FSx for ONTAP. If an app that uses file paths can use NFS or SMB, mounting the volume over NFS or SMB avoids Mountpoint's write constraints. If the primary copy of the data is in an S3 general purpose bucket, mount that bucket with Mountpoint ([basis](../../../docs/mountpoint-vs-s3-access-points.en.md#is-there-a-basis-for-using-mountpoint-on-fsx-for-ontap-data)).

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [Playbook note on S3 Access Points constraints](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese). They are not copied into this page.

## Architecture and flow

Mountpoint translates file operations into S3 API calls. After the S3 IAM decision, the permissions of the file system user set on the access point decide ([FSx for ONTAP User Guide](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/s3-ap-manage-access-fsxn.html), read on 2026-11-24).

## Setup steps

The Mountpoint documents say an access point of an S3 general purpose bucket can be given by ARN or alias ([CONFIGURATION.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md), read on 2026-11-24).

```bash
mount-s3 arn:aws:s3:region:account-id:accesspoint/my-access-point /path/to/mount
mount-s3 my-access-point-hrzrlukc5m36ft7okagglf3gmwluquse1b-s3alias /path/to/mount
```

The documents do not say whether the alias of an FSx for ONTAP access point (`-ext-s3alias`) can be given in this form. On 2026-11-24 it mounted with both the alias and the ARN ([record](../../../benchmarks/records/2026-11-24-client-tools-stage3.en.md)).

## Verification steps

Run them in the Mountpoint section of the [stage 3 runbook](../../../benchmarks/stage3-runbook.en.md). As a control that should succeed, first list the same alias with AWS CLI. If the mount fails, keep the `mount-s3` error and the debug log as the evidence.

## Known constraints

- The constraints on the access point side are in the Playbook.
- By default only creating new files is allowed. Overwrite needs `--allow-overwrite` and delete needs `--allow-delete`.
- Rename and append apply only to S3 Express One Zone.
- Creating a directory is a local-only operation, and an existing directory can be neither removed nor renamed.
- The Mountpoint README says it is designed for Amazon S3. It may work on other storage services with S3-like APIs, but those uses are not supported. It does not say whether FSx for ONTAP access points fall under this.

The sources are [SEMANTICS.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/SEMANTICS.md) and the [README](https://github.com/awslabs/mountpoint-s3/blob/main/README.md) (SEMANTICS.md read on 2026-11-24, the README on 2026-12-06).

## How to choose

| Item | Content |
|---|---|
| Suited to | For Mountpoint in general, applications that mostly read large objects, and writing new files sequentially from one client. No public material was found for using it on FSx for ONTAP access points ([basis](../../../docs/mountpoint-vs-s3-access-points.en.md#is-there-a-basis-for-using-mountpoint-on-fsx-for-ontap-data)) |
| Constraints | The documents do not say whether it is supported. Rename and append failed, the same as on a general purpose bucket (2026-11-24) |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

Unmount with `umount`. The access point and the bucket created in stage 3 are removed by the cleanup script in the runbook.

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| Current version (1.25.0) | `D` | [Mountpoint changelog](https://github.com/awslabs/mountpoint-s3/blob/main/mountpoint-s3/CHANGELOG.md), 2026-12-04 (unchanged since 2026-11-24) |
| File operation behavior | `D` | [SEMANTICS.md](https://github.com/awslabs/mountpoint-s3/blob/main/doc/SEMANTICS.md), 2026-11-24 |
| Setup steps | `M` | [2026-11-24 record](../../../benchmarks/records/2026-11-24-client-tools-stage3.en.md) |
| Verification steps | `M` | [2026-11-24 record](../../../benchmarks/records/2026-11-24-client-tools-stage3.en.md) |
