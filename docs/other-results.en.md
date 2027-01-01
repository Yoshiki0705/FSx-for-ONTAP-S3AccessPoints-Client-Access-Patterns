# Results confirmed in other repositories

🌐 **Language**: [日本語](other-results.md) | **English**

This repository is scoped to client tools. The rest of the checks are held by the Playbook (another repository that holds the specifications and limits of FSx for ONTAP S3 Access Points) and by the other Spokes (other repositories, each covering one theme). On this page you can look up whether an item this repository has not checked has been checked in another repository. It does not copy values or procedures, so read the numbers at each link. The Playbook's [locator of verification results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) (in Japanese) points to the records by topic.


> **Classification**: The "Status" column follows the classification of the linked document. "Measured" means the linked record holds a result measured on real hardware. This repository did not re-run it, so it is not `M` in this repository's confirmation levels ([definition of the levels](../README.en.md#confirmation-levels)). Versions, configurations and dates are at the links. Links are fixed to the Playbook commit in [reference pins](reference-pins.md) and to the commits of the Spokes listed there. Checked on 2026-12-04 (Japan time). Only the LucidLink row was searched again, on 2026-12-24. Records added to other repositories on or after 2026-12-05 are not reflected here.

## Items with results

| Item | Status | Where the result is | Scope note |
|---|---|---|---|
| Reading over SMB a file written through the S3 API, on UNIX and NTFS volumes | Measured (counts at the link) | [Playbook: reading a file written through S3 Access Points over NFS and SMB](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-points-write-read-over-nfs-versions.md) (Japanese) | Measured with an SVM (an ONTAP virtual storage server) not joined to AD (Active Directory), in a workgroup setup, and a Linux cifs client. Windows clients and an AD-joined SVM are not measured in this note |
| Reading over SMB through a FlexCache volume (a cache volume that holds the data of an origin volume in another place) on an AD-joined SVM (2026-08-10) | Measured (one record) | The section on reading over SMB after a `PutObject` to a new key, in the Playbook note above | Measured through a FlexCache volume, not on the origin volume. The environment differs from the other measurements in the note, and the values are not compared |
| NTFS volume and an access point with a WINDOWS-type file system user | Measured (includes single observations) | [App-Modernization Patterns: stage 3](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/6eaf78ce74d3340478e0578a45a2e5023c659e04/docs/en/stage-3-s3-access-points.md), [stage 1](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/6eaf78ce74d3340478e0578a45a2e5023c659e04/docs/en/stage-1-multiprotocol.md) | ONTAP 9.19.1P3, Single-AZ, one volume |
| The boundary of the per-object limits (50 GiB upload, 5 GiB per part) and downloading files larger than 50 GiB | Measured (includes single observations) | [Playbook: S3 Access Points constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese), the sections on size limits that differ by direction and on multipart | Measured with an internet-origin access point. How the completion time relates to size is not measured |
| Allow and deny by an AI agent's ID (`aws:OriginIdentity/Subject`) in the access point policy, and reading from an agent without a VPC (2026-12-04) | Measured (once each, with controls) | [Playbook: routes from an agent outside the VPC to the data](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/agent-access-routes-after-reinvent-2026.md) (Japanese page) | Results in `us-east-1`, with an internet-origin access point and a UNIX `root` file system user. Not measured in this repository |
| Reads and writes from AWS Lambda | Measured | [App-Modernization Patterns: stage 3](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/6eaf78ce74d3340478e0578a45a2e5023c659e04/docs/en/stage-3-s3-access-points.md) | VPC-origin access point, Lambda runtime .NET 10 |
| Reads from Amazon Athena, AWS Glue, Amazon EMR, Amazon Bedrock and Snowflake. Iceberg writes through Athena and the Glue Data Catalog | Measured (Iceberg writes: 2026-08-06) | [Lakehouse Integrations: compatibility matrix](https://github.com/Yoshiki0705/FSx-for-ONTAP-Lakehouse-Integrations/blob/f40466007701876965e6a7b9edc1387f6f5bf675/docs/en/compatibility-matrix.md) | The records centre on internet-origin access points. The page says Athena cannot be used with a VPC-origin access point |

## Items with no result found in other repositories

For the following items, `origin/main` of the Playbook and each Spoke was searched on 2026-12-04 and no measurement record was found. Only documents describe them. LucidLink was searched again on 2026-12-24 (15 repositories, `origin/main`) and no measurement record was found; the only match was one row of the Playbook's locator that points to this page.

| Item | State |
|---|---|
| LucidLink Connect and LucidLink filespace | Only the manual checklists in this repository. No record in other repositories |
| Microsoft Copilot Studio and Microsoft 365 Copilot reading FSx for ONTAP data (`origin/main` of 17 repositories searched on 2027-01-01) | No measurement record. One row in the Playbook [decision table](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/decision-trees/ai-agent-service-data-access.md) (in Japanese), and the detail page is not written yet. The [page in this repository](../patterns/mcp/copilot-studio/README.en.md) stops at what the official documentation says |

A note that is not in the table: no other repository has a record of reproducing the AWS Transfer Family constraints (rename, append, VPC-origin refusal) on real hardware. I measured them in this repository ([2026-12-05 record](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)). The Playbook's [constraints note section](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md#transfer-family-経由の制約と-1-回の実測) (in Japanese) gives the guide as the primary source and copies this record as a supplement.

When a record appears, move the item from this table to the one above.

## Items not measured, and why

| Item | Reason |
|---|---|
| An access point on a volume whose security style is mixed | Not a measurement target. The AWS documentation says the mixed mode is not required for multi-protocol access and is recommended only for advanced users ([Updating volumes](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/updating-volumes.html)). The Playbook says not to choose mixed ([note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/multiprotocol-identity/notes/adding-a-protocol-does-not-need-a-clone.md), in Japanese), because the permission model switches with the type of client that last changed the permissions. The compatibility matrix has no row for this configuration either |

"No record" and "not measured" are different. The second is listed because measuring a configuration that is not chosen would not help a reader decide.

## How to search

This section is for people who change this repository. If you only want to choose a tool, you do not need it. The search procedure and how to update the check date are in rule 5 of [AGENTS.md](../AGENTS.md) (Japanese).
