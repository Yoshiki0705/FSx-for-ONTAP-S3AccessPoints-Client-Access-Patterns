# AWS Transfer Family: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: `M` means the step was run on real hardware in this repository and the result was recorded (not necessarily a success). `D` means the official documents say so. `C` means neither ([legend](../../../docs/compatibility-matrix.en.md)).
>
> **Result**: With AWS Transfer Family over SFTP, using an Amazon FSx for NetApp ONTAP (FSx for ONTAP) access point alias, upload, download, delete, creating a directory and overwriting an existing key succeeded. A 5,905,580,032-byte (5.5 GiB) upload also succeeded in 130 seconds, and the SHA-256 matched the original over NFS. What failed was rename, upload to a temporary name followed by rename, and append (all `Operation unsupported`), and connecting to an access point whose network origin is a VPC (`Permission denied`). When a policy that denies requests from outside the VPC with `aws:SourceVpc` was attached to an internet-origin access point, Transfer Family was denied too (2026-12-05 and 2026-12-06, once each). FTP, FTPS, AD authentication, a custom identity provider and WinSCP were not measured (the Adoption-Playbook [note on the ways users reach the data](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/playbooks/02-design/notes/how-end-users-reach-the-data.md) (Japanese) and `docs/en/s3-access-points-usecase-map.md` of FSx-for-ONTAP-Container-Datastore-Patterns list FTP and FTPS, both based on AWS documentation; where the records are is shown in the Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md)).
>
> **First run**: prepare an internet-origin access point, a Transfer Family server, a role and a user ("Setup steps"), then run the five lines of "Verification steps", replacing `<alias>` and the other values. The command that gets the alias is in the "Values to replace" table.

## Overview and target use cases

The setup lets an SFTP client read and write files on the volume through Transfer Family. Transfer Family calls S3 APIs against the access point alias ([Access your FSx for NetApp ONTAP file systems with Transfer Family](https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html)). The target is handing files on the volume to partners or external users, and receiving files from them, over SFTP.

## Prerequisites

- The specification and limits of access points are in the [constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) of the Adoption-Playbook (the index above this repository). They are not copied into this page.
- Conditions the AWS documentation lists (`D`, read on 2026-12-24): a file system on ONTAP 9.17.1 or later, and the file system and the access point in the same Region and the same account. The ONTAP version of the measured file system was not read on 2026-12-05 and 2026-12-06 (9.19.1P4 on 2026-11-27, on the same file system).
- Set the network origin of the access point to the internet. Requests from Transfer Family come from outside the VPC, so an access point with VPC origin denies them (the AWS documentation; in the records too, both listing and uploading returned `Permission denied` with VPC origin). The AWS documentation says the traffic between Transfer Family and the access point stays on the AWS backbone.
- Effect of using internet origin: an access point with internet origin cannot be narrowed by network. Only the IAM role, the access point policy and the file system user's permissions decide. A deny with `aws:SourceVpc` for outside the VPC also denied Transfer Family (2026-12-06, once). How the Block Public Access settings act on an access point with internet origin was not measured (reason: out of scope). One volume can have several access points. The 2026-11-27 record attached three: two with VPC origin and one with internet origin. If you create one internet-origin access point just for Transfer Family and have the other tools connect to a VPC-origin access point, you can limit the internet origin to the Transfer Family path. I did not run Transfer Family and other tools together in this arrangement on real hardware (reason: out of scope).
- Permissions of the file system user: what Transfer Family users can do is decided by the permissions of the file system user set on the access point ([FSx for ONTAP User Guide](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/s3-ap-manage-access-fsxn.html)).

## Architecture and flow

An SFTP client connects to the Transfer Family server. After authentication, Transfer Family assumes the IAM role tied to the user and calls S3 APIs against the access point. The IAM role and the access point policy decide first, then the permissions of the file system user decide. The measured setup was an SFTP-only server (domain S3, service-managed users) placed in a VPC and exposed with an Elastic IP, with a security group that allowed only port 22 from the operator's source IP. The 5.5 GiB check on 2026-12-06 was made from inside the same VPC, connecting to the internal IP of the server.

## Setup steps

### Values to replace

| Value | Meaning | How to get it |
|---|---|---|
| `<alias>` | The access point alias, used to map the user's home | `aws fsx describe-s3-access-point-attachments --region <region> --names <access point name> --query 'S3AccessPointAttachments[0].S3AccessPoint.Alias' --output text` (`<region>` and `<access point name>` are the values you used when you created it; the same command as the "Values to replace" table in the [AWS CLI pattern](../aws-cli/README.en.md)) |
| `<access point ARN>` | The access point ARN, used as `Resource` in the IAM role policy (the alias cannot be used there) | The command above, with `--query` set to `S3AccessPointAttachments[0].S3AccessPoint.ResourceARN` |
| `<server ID>` | The ID of the Transfer Family server (starts with `s-`) | `aws transfer list-servers` |
| `<role ARN>` | The ARN of the IAM role for Transfer Family, with the policy below | The IAM console or `aws iam get-role` |
| `<user name>` and `<prefix>` | The SFTP user name, and the first part of the key that becomes that user's home | You decide |

### IAM role policy

This is the example in the AWS documentation (`D`). Write the access point ARN, not the alias, in `Resource`. The measured role allowed only read and write on the two access points.

Set the trust policy of the role so that `Service` under `Principal` is `transfer.amazonaws.com` and `Action` is `sts:AssumeRole` ([Create an IAM role and policy](https://docs.aws.amazon.com/transfer/latest/userguide/requirements-roles.html), read on 2026-12-24). In the console, choose "AWS service" as the trusted entity type and "Transfer" as the use case ([Access your FSx for NetApp ONTAP file systems with Transfer Family](https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html)). To avoid the confused deputy problem, AWS recommends adding the conditions `aws:SourceAccount` (the account that owns the server) and `aws:SourceArn` (`arn:aws:transfer:<region>:<account ID>:user/*`). The text of the trust policy of the measured role was not kept in the record.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowFileOperations",
      "Effect": "Allow",
      "Action": ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:GetObjectTagging", "s3:PutObjectTagging"],
      "Resource": "<access point ARN>/object/*"
    },
    {
      "Sid": "AllowDirectoryOperations",
      "Effect": "Allow",
      "Action": ["s3:ListBucket", "s3:GetBucketLocation"],
      "Resource": "<access point ARN>"
    }
  ]
}
```

### Creating a user

Create the server with the AWS procedure. The measured server was placed in a VPC as Internet Facing, with an Elastic IP and a security group chosen for each subnet ([Create a server in a virtual private cloud](https://docs.aws.amazon.com/transfer/latest/userguide/create-server-in-vpc.html), read on 2026-12-24). How to create a public endpoint outside a VPC is in [Create an SFTP-enabled server](https://docs.aws.amazon.com/transfer/latest/userguide/create-server-sftp.html), and that document says a public endpoint cannot restrict traffic with security groups. The command that created the measured server was not kept in the record. The arguments of `create-user` below also follow the AWS documentation, and I have not confirmed that they are the same as the ones run in the measurements. Map the user's home to the first part of a key under the access point alias with a logical directory. Access point ARNs and virtual-hosted-style URIs cannot be used, only the alias (the AWS documentation).

```bash
aws transfer create-user \
    --server-id <server ID> \
    --user-name <user name> \
    --role <role ARN> \
    --home-directory-type LOGICAL \
    --home-directory-mappings '[{"Entry": "/", "Target": "/<alias>/<prefix>"}]'
```

Register the SSH public key with `--ssh-public-key-body` of `create-user`, or with `aws transfer import-ssh-public-key`.

### SFTP client settings

Turn off uploading to a temporary name followed by rename, resuming transfers, and append (the AWS documentation; in WinSCP, turn off transfer to a temporary file name under "Endurance"). The measurements used OpenSSH `sftp`. WinSCP was not measured (reason: out of scope; the record only checks success or failure of SFTP).

## Verification steps

A check that takes a few minutes. Before the operations, list the same alias with AWS CLI to confirm that the access point itself works (the control).

```bash
aws s3api list-objects-v2 --bucket <alias> --max-keys 1
echo hello > ./check.txt
printf 'ls\nput check.txt check.txt\nget check.txt check.copy.txt\nrm check.txt\n' > batch.txt
sftp -b batch.txt -i <path to private key> <user name>@<server endpoint>
sha256sum ./check.txt ./check.copy.txt
```

- Line 1 (control): confirm it succeeds. If it fails here, check IAM, the network origin and the spelling of the alias, not Transfer Family.
- Line 4: listing, upload, download and delete finish without errors.
- Line 5: if the two hashes match, the downloaded file is the same as the original (on macOS, use `shasum -a 256`).
- When it fails, the causes observed in the records were an access point whose network origin is a VPC (`readdir("/"): Permission denied`, and `dest open ... Permission denied` for upload) and an attached `aws:SourceVpc` deny (`Permission denied`). In both cases the SFTP message does not give the reason for the denial. The error that the S3 API returned behind the service was not checked because CloudTrail was not read (reason: out of scope).

## Known constraints

- The constraints on the access point side are in the constraints note of the Adoption-Playbook.
- Turn off uploading to a temporary name followed by rename, resuming transfers, and append in the SFTP client before you use it. Rename, upload to a temporary name followed by rename, and append failed with `Operation unsupported` (2026-12-05, once each). With an SFTP client that uploads to a temporary name, the upload itself succeeds, the rename fails, and the temporary-name file remains on the volume. The AWS documentation also says rename and append are not supported.
- Set the network origin of an access point used with Transfer Family to the internet. An access point whose network origin is a VPC returned `Permission denied` for both listing and upload (2026-12-05, once). When a policy that denies requests from outside the VPC with `aws:SourceVpc` was attached to an internet-origin access point, uploads of 1 MiB and 5.5 GiB returned `Permission denied`, and they succeeded once the policy was removed (2026-12-06, once). You cannot attach this deny to an access point that a service outside the VPC uses.
- Before you send a large file, check the limit per object (50 GiB; the AWS documentation) and the largest size measured (5.5 GiB).
  - Observation: a 5,905,580,032-byte (5.5 GiB) upload succeeded in 130 seconds, a file of the same size appeared over NFS, and the SHA-256 matched the original (2026-12-06, once). Operations that succeeded: upload, download (SHA-256 matched the original), delete, creating and removing a directory, upload under another name, and overwriting an existing key.
  - Disagreement in sources: according to `docs/en/s3-access-points-usecase-map.md` of FSx-for-ONTAP-Container-Datastore-Patterns, an AWS Storage Blog post on SFTP says 5 GB per file, and that document lists the disagreement as unresolved. The 5.5 GiB success is evidence for that point.
  - Not measured: uploads larger than 5.5 GiB (reason: out of scope). The Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md) shows where records of the 5 GiB boundary are.
- Not measured: FTP, FTPS, AD authentication, a custom identity provider, other SFTP clients such as WinSCP, and parallel transfers and performance (all reason: out of scope; the record only checks success or failure of SFTP). The Adoption-Playbook and FSx-for-ONTAP-Container-Datastore-Patterns list FTP and FTPS from AWS documentation, not from measurements.

## How to choose

| Item | Content |
|---|---|
| Suited to | Handing files on the volume to others and receiving files from them over SFTP. SFTP clients that do not use rename or append |
| Constraints | An access point with internet network origin is required. The `aws:SourceVpc` deny cannot be attached. Rename and append cannot be used |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

- Delete what you created, starting with what has the fewest dependencies: the Transfer Family user, the server, the IAM role for the service, the Elastic IP and the security group. In the records, each resource was read back with describe after deletion, and `ResourceNotFoundException`, `InvalidAllocationID.NotFound`, `InvalidGroup.NotFound` and `NoSuchEntity` were confirmed (2026-12-05).
- If a file uploaded to a temporary name remains on the volume after a failure, remove it with `rm` in SFTP.
- Files overwritten or deleted over SFTP cannot be restored on the S3 side, because access points do not support S3 versioning. Whether a volume Snapshot can restore them was not measured in this repository (reason: out of scope).
- To remove the volume and access point created for a test, follow the cleanup in the [runbook for the hands-on checks](../../../benchmarks/stage3-runbook.en.md).

## Confirmation level and sources

The environment was a UNIX security style volume on a first-generation single-AZ FSx for ONTAP file system in ap-northeast-1, an access point with file system user `root`, and OpenSSH `sftp` on the operator's Mac. Each operation was run once.

| Item | Level | Source |
|---|---|---|
| Configuration, IAM and constraint statements | `D` | [Transfer Family and FSx for ONTAP](https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html), 2026-12-24 |
| SFTP operations (1 MiB and 512 KiB) and the denial by network origin | `M` | [2026-12-05 record](../../../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md) |
| The 5.5 GiB upload and the `aws:SourceVpc` deny | `M` | [2026-12-06 record](../../../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md). The Adoption-Playbook [location map of recorded results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md) also shows where records of the 5 GiB boundary are |
| FTP, FTPS, AD authentication, a custom identity provider, WinSCP | `C` | Not measured here. The Adoption-Playbook [note on the ways users reach the data](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/playbooks/02-design/notes/how-end-users-reach-the-data.md) lists FTP and FTPS from AWS documentation |
