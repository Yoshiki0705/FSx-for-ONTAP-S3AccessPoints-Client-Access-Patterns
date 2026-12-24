# File Mover Express: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: `M` means the step was run on real hardware in this repository and the result was recorded (not necessarily a success). `D` means the official documents say so. `C` means neither ([legend](../../../docs/compatibility-matrix.en.md)).
>
> **Result**: With File Mover Express 1.2.0 (the Linux CLI) against an Amazon FSx for NetApp ONTAP (FSx for ONTAP) access point, downloads succeeded and the SHA-256 of the three downloaded files matched the originals. Uploads (1 MiB, 100 MiB and a text file) and hot folder ingest failed with `InvalidStorageClass` in all three configurations of `storageClass`: `FSX_ONTAP`, `fsx_ontap` and empty (2026-12-06, once each).
>
> **First run**: write a transfer profile in the configuration file ("Configuration file"), then run the three lines of "Verification steps", replacing `<alias>`. The command that gets the alias is in the "Values to replace" table. Uploads fail in 1.2.0, so make the first check a download.

## Overview and target use cases

File Mover Express is a transfer tool that awslabs publishes under Apache-2.0. It sends media from shooting and production sites between a local file system and S3 with integrity checks, and it can send files placed in a hot folder automatically ([awslabs/filemoverexpress](https://github.com/awslabs/filemoverexpress), read on 2026-12-06). With FSx for ONTAP, one use would be putting footage straight onto the volume that editors use over SMB, but in 1.2.0 uploads fail ("Known constraints"). A comparison with other tools is in the [per-tool results table](../../../docs/tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap).

## Prerequisites

- The specification and limits of access points are in the [constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) of the Adoption-Playbook (the index above this repository). They are not copied into this page.
- The prerequisites for network origin, IAM and the file system user are the same as "Prerequisites" in the [AWS CLI pattern](../aws-cli/README.en.md).
- Credentials come from an AWS CLI named profile. In the measurements, a `default` profile with only a region used the EC2 instance role.

## Architecture and flow

A daemon runs the transfers, controlled from the GUI or the CLI. In `bucket` of a transfer profile (`transferProfiles`) in the configuration file, write the access point alias in place of a bucket name.

## Setup steps

### Values to replace

| Value | Meaning | How to get it |
|---|---|---|
| `<alias>` | The access point alias (of the form `<name>-<metadata>-ext-s3alias`) | `aws fsx describe-s3-access-point-attachments --region <region> --names <access point name> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text` (`<access point name>` is the name you gave it; the same command as the "Values to replace" table in the [AWS CLI pattern](../aws-cli/README.en.md)) |
| `<region>` | The Region of the access point. The measurements used `ap-northeast-1` | The FSx for ONTAP console, or what you specified when you created the file system |
| `ap` | The name of the transfer profile, passed as `[remote-configuration]` in the commands | You decide |

### Configuration file

On macOS and Linux, edit `~/.filemoverexpress/configuration.yaml` ([Configuration](https://github.com/awslabs/filemoverexpress/blob/main/docs/Configuration.md), read on 2026-12-24).

```yaml
protocols:
  s3:
    transferProfiles:
      ap:
        bucket: "<alias>"
        region: "<region>"
        profile: "default"
```

The documentation lists the accepted values of `storageClass` as `reduced_redundancy`, `standard_ia`, `onezone_ia`, `intelligent_tiering`, `glacier`, `deep_archive` and `glacier_ir`, and gives `standard` as the default. `FSX_ONTAP` is not in that list. If you leave `storageClass` out, as in the configuration above, the default `standard` is attached, so uploads fail.

### Commands

The command forms are from the upstream documentation ([Using the CLI](https://github.com/awslabs/filemoverexpress/blob/main/docs/Using-the-CLI.md), read on 2026-12-24). The exact arguments of the commands run in the measurements were not kept in the record.

```bash
filemoverexpress validate-credentials ap
filemoverexpress download ap ./downloads/ <prefix>/<file name>
# Fails with InvalidStorageClass in 1.2.0
filemoverexpress upload ap ./upload-test.txt
```

## Verification steps

A check that takes a few minutes, when you already have an access point and a client that can connect to it.

```bash
aws s3api put-object --bucket <alias> --key <prefix>/control.txt --body ./control.txt
filemoverexpress validate-credentials ap
filemoverexpress download ap ./downloads/ <prefix>/control.txt
```

- Line 1 (control): confirm that AWS CLI `put-object` (without `--storage-class`) succeeds. If it fails here, check IAM, the network origin and the spelling of the alias, not File Mover Express.
- Line 2: authentication and connection succeed.
- Line 3: compare the SHA-256 of the downloaded file with the original `control.txt`. If they match, it succeeded.
- Checking uploads: `filemoverexpress upload ap ./upload-test.txt` fails in 1.2.0 with `InvalidStorageClass: The storage class you specified is not valid`. As a control, AWS CLI `put-object` succeeded with no `--storage-class` and with `FSX_ONTAP`, and failed with `InvalidStorageClass` for `STANDARD` (2026-12-06, once each).
- Check results by mounting the same volume over NFS. The steps and results are in the [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md#file-mover-express-ingesting-media-into-the-volume).

## Known constraints

- Do not use uploads or hot folder ingest of 1.2.0 against an access point. 1.2.0 always sends a storage class with uploads. It converts the configured value into one of eight AWS classes, and anything else becomes `STANDARD` (`upload.go` in the source, read on 2026-12-06). With `aws s3api put-object`, the access point rejected `STANDARD` with `InvalidStorageClass`, and accepted no storage class and `FSX_ONTAP` (once each). Other storage classes were not measured (reason: out of scope). A file placed in a hot folder failed the same way, and the daemon scheduled a retry.
- Downloads work. The responses carried no checksum, so the SDK skipped response validation.
- On 2026-12-06 I proposed upstream a change that accepts `FSX_ONTAP` or allows omitting the storage class ([issue #224](https://github.com/awslabs/filemoverexpress/issues/224)). I do not know when it will be addressed.
- Not measured: listing and deleting, versions other than 1.2.0, and how to stop the daemon and how to confirm that no retries remain (all reason: out of scope; the record only checks whether ingest succeeds).

## How to choose

| Item | Content |
|---|---|
| Suited to | With 1.2.0, downloading media from the volume. Ingest cannot be used until a version can omit the storage class or send `FSX_ONTAP` |
| Constraints | The known constraints above |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

- Remove the transfer profile (`ap` under `transferProfiles`) from the configuration file.
- If you use a hot folder, remove the `hotFolders` entry or set `enabled: false` (an item in the documentation's configuration example). How to stop the daemon, and how to confirm that no retries remain, were not measured (reason: out of scope).
- To remove the volume and access point created for a test, follow the cleanup in the [runbook for the hands-on checks](../../../benchmarks/stage3-runbook.en.md).

## Confirmation level and sources

The environment was a UNIX security style volume on a first-generation single-AZ FSx for ONTAP file system in ap-northeast-1, an access point with VPC origin and file system user `root`, and an EC2 instance (Amazon Linux 2023) in the same subnet. Each operation was run once.

| Item | Level | Source |
|---|---|---|
| Configuration and CLI | `D` | [Configuration](https://github.com/awslabs/filemoverexpress/blob/main/docs/Configuration.md), [Using the CLI](https://github.com/awslabs/filemoverexpress/blob/main/docs/Using-the-CLI.md), 2026-12-06 and 2026-12-24 |
| Measured version | `M` | 1.2.0 (the Linux CLI, 2026-12-06). Objects of 1 MiB, 100 MiB and a text file |
| Setup steps | `M` | [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md) |
| Verification steps | `M` | [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md) |
