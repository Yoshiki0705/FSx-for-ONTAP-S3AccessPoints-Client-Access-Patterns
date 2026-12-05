# Results confirmed in other repositories

This repository is scoped to client tools. The Playbook and the other Spokes hold the rest of the checks. This page points to records that this repository did not measure but another repository did, for using S3 Access Points. It does not copy values or procedures, so read the numbers at each link. The Playbook's [locator of verification results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md) (in Japanese) points to the records by topic.

🌐 **Language**: [日本語](other-results.md) | **English**

> **Classification**: The "Status" column follows the classification of the linked document. This repository did not re-run any of them. Versions, configurations and dates are at the links. Links are fixed to the Playbook commit in [reference pins](reference-pins.md) and to the commit written in each row for other Spokes. Checked on 2026-12-04 (Japan time).

## Items with results

| Item | Status | Where the result is | Scope note |
|---|---|---|---|
| Reading over SMB a file written through the S3 API, on UNIX and NTFS volumes | Measured (counts at the link) | [Playbook: reading a file written through S3 Access Points over NFS and SMB](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-points-write-read-over-nfs-versions.md) (Japanese) | Measured with an SVM not joined to AD (workgroup) and a Linux cifs client. Windows clients and an AD-joined SVM are not measured in this note |
| Reading over SMB through a FlexCache volume on an AD-joined SVM (2026-08-10) | Measured (one record) | The section on reading over SMB after a `PutObject` to a new key, in the Playbook note above | Measured through a FlexCache volume, not on the origin volume. The environment differs from the other measurements in the note, and the values are not compared |
| NTFS volume and an access point with a WINDOWS-type file system user | Measured (includes single observations) | [App-Modernization Patterns: stage 3](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/f28e0f992081ecde8d3d73778a7628ef81d1ea43/docs/en/stage-3-s3-access-points.md), [stage 1](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/f28e0f992081ecde8d3d73778a7628ef81d1ea43/docs/en/stage-1-multiprotocol.md) | ONTAP 9.19.1P3, Single-AZ, one volume |
| The boundary of the per-object limits (50 GiB upload, 5 GiB per part) and downloading files larger than 50 GiB | Measured (includes single observations) | [Playbook: S3 Access Points constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese), the sections on size limits that differ by direction and on multipart | Measured with an internet-origin access point. How the completion time relates to size is not measured |
| Reads and writes from AWS Lambda | Measured | [App-Modernization Patterns: stage 3](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/f28e0f992081ecde8d3d73778a7628ef81d1ea43/docs/en/stage-3-s3-access-points.md) | VPC-origin access point, Lambda runtime .NET 10 |
| Reads from Amazon Athena, AWS Glue, Amazon EMR, Amazon Bedrock and Snowflake. Iceberg writes through Athena and the Glue Data Catalog | Measured (Iceberg writes: 2026-08-06) | [Lakehouse Integrations: compatibility matrix](https://github.com/Yoshiki0705/fsxn-lakehouse-integrations/blob/84724f54d7510016718002e6a16fec540ef88378/docs/en/compatibility-matrix.md) | The records centre on internet-origin access points. The page says Athena cannot be used with a VPC-origin access point |

## Items with no result found in other repositories

For the following items, I searched `origin/main` of the Playbook and each Spoke on 2026-12-04 and found no measurement record. Only documents describe them.

| Item | State |
|---|---|
| File Mover Express, LucidLink Connect and LucidLink Suite | Only the manual checklists in this repository. No record in other repositories |

Reproducing the AWS Transfer Family constraints (rename, append, VPC-origin refusal) in my own environment has no record in other repositories. It is in this repository's [2026-12-05 record](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md). The Playbook's [constraints note section](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md#transfer-family-経由の制約と-1-回の実測) (in Japanese) gives the guide as the primary source and copies this record as a supplement.

When a record appears, move the item from this table to the one above.

## Items not measured, and why

| Item | Reason |
|---|---|
| An access point on a volume whose security style is mixed | Not a measurement target. The AWS documentation says the mixed mode is not required for multi-protocol access and is recommended only for advanced users ([Updating volumes](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/updating-volumes.html)). The Playbook says not to choose mixed ([note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/multiprotocol-identity/notes/adding-a-protocol-does-not-need-a-clone.md), in Japanese), because the permission model switches with the type of client that last changed the permissions. The compatibility matrix has no row for this configuration either |

"No record" and "not measured" are different. The second is listed because measuring a configuration that is not chosen would not help a reader decide.

## How to search

`tools/spoke_search.py` in the Playbook searches the other repositories by their `origin/main` content. It does not read working copies.

```bash
make spoke-search Q='"Transfer Family" "access point"'
```

Run it before writing "not run" or "not measured". The procedure is rule 5 in [AGENTS.md](../AGENTS.md).
