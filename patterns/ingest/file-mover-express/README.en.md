# File Mover Express: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: Configuration and the CLI are confirmed from the official documents (`D`, 2026-12-06). Behavior against FSx for ONTAP access points was measured with 1.2.0 on 2026-12-06 (`M`). Measured: downloads succeeded with matching SHA-256. Uploads and hot folder ingest all failed with `InvalidStorageClass`.

## Overview and target use cases

File Mover Express is a transfer tool that awslabs publishes under Apache-2.0. It sends media from shooting and production sites between a local file system and S3 with integrity checks, and it can send files placed in a hot folder automatically ([awslabs/filemoverexpress](https://github.com/awslabs/filemoverexpress), read on 2026-12-06). With FSx for ONTAP, the form would be putting footage straight onto the volume that editors use over SMB. A comparison with other tools is in the [collecting table in the use cases](../../../docs/use-cases.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap).

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [Playbook note on S3 Access Points constraints](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese). They are not copied into this page.

## Architecture and flow

A daemon runs the transfers, controlled from the GUI or the CLI. Credentials come from an AWS CLI named profile. In the 2026-12-06 run, a `default` profile with only a region used the EC2 instance role.

## Setup steps

Put the access point alias in `bucket` of a transfer profile in `~/.filemoverexpress/configuration.yaml`.

```yaml
protocols:
  s3:
    transferProfiles:
      ap:
        bucket: "<alias>"
        region: "ap-northeast-1"
        profile: "default"
```

## Verification steps

As a control that should succeed, run AWS CLI `put-object` (without `--storage-class`) against the same alias. Then run `filemoverexpress validate-credentials`, `upload`, and `download`, and check the result on the NFS-mounted volume. The steps and results are in the [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md#file-mover-express-ingesting-media-into-the-volume).

## Known constraints

- 1.2.0 always sends a storage class with uploads. The configuration accepts eight AWS classes, and anything else becomes `STANDARD` (`upload.go` in the source, read on 2026-12-06). The access point rejected `STANDARD` with `InvalidStorageClass` and accepted only `FSX_ONTAP` or no storage class. So uploads and hot folder ingest cannot be used.
- Downloads work. The responses carried no checksum, so the SDK skipped response validation.
- On 2026-12-06 I proposed upstream a change that accepts `FSX_ONTAP` or allows omitting the storage class ([issue #224](https://github.com/awslabs/filemoverexpress/issues/224)). I do not know when it will be addressed.

## How to choose

| Item | Content |
|---|---|
| Suited to | With 1.2.0, downloading media from the volume. Ingest cannot be used until a version can omit the storage class or send `FSX_ONTAP` |
| Constraints | The known constraints above |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

Stop the daemon and remove the transfer profile from the configuration in `~/.filemoverexpress/`. Check in the log that no hot folder retries remain.

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| Configuration and CLI | `D` | [Configuration](https://github.com/awslabs/filemoverexpress/blob/main/docs/Configuration.md), [Using the CLI](https://github.com/awslabs/filemoverexpress/blob/main/docs/Using-the-CLI.md), 2026-12-06 |
| Setup steps | `M` | [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md) |
| Verification steps | `M` | [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md) |
