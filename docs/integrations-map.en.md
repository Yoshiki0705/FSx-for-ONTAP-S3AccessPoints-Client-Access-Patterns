# Integration map: AWS services and products, use cases, client tools

🌐 **Language**: [日本語](integrations-map.md) | **English**

> **Classification**: The behavior of each integration target is as described in AWS and NetApp documents, blogs, and the author's validation articles (read on 2026-11-25, Japan time). What was run on real hardware is the operations of AWS CLI, s5cmd, rclone, rclone mount, Mountpoint for Amazon S3, File Mover Express, and SFTP through Transfer Family against access points. The behavior of the integration targets' own services was not measured in this repository.

S3 Access Points on Amazon FSx for NetApp ONTAP (FSx for ONTAP below) show volume files to anything that reads the S3 API. When the other side reads the access point directly, no client tool is involved. Client tools matter on the other side of the operation: loading data, checking it, and moving it to and from buckets.

Terms and the range of records. Each operation was run once on one setup, and the records run from 2026-11-24 to 2026-12-21 (the list is in the paragraph before the [per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap)). Checks made in other repositories are in [results confirmed in other repositories](other-results.en.md). The use case IDs (N1 to N8, E1 to E9) and source IDs (U1 to U28) are those in the tables of [Use cases](use-cases.en.md). The Playbook is another repository that holds the specifications and limits of FSx for ONTAP S3 Access Points, and the network origin is where an access point can be used from (a VPC or the internet).

## Integration targets and use cases

The classes differ by the kind of public evidence, not by product merit. A target missing from the table is one this repository did not look into, not one that is unsupported.

| Target | Type | Expected use case | Evidence class | Client tools involved | Source |
|---|---|---|---|---|---|
| Amazon Athena and AWS Glue Data Catalog | AWS service | N1, E1: SQL analysis of file-share data | Official expectation | AWS CLI (loading and checking data) | U6, U5 |
| AWS Glue (Apache Spark, Python shell, Ray) | AWS service | N1, E1: ETL, with results written back to the same volume | Official expectation | AWS CLI (checking) | U6 |
| Amazon Bedrock Knowledge Bases | AWS service | N2: RAG over a document share | Official expectation | AWS CLI (loading and checking documents) | U6 |
| Amazon Quick (the name differs by source; see the note below the table) | AWS service | N2, N3, E1: Give an access point alias as an S3 integration and make a knowledge base (the steps in U5). U7 also shows dashboards over summarized data and scheduled automations in its example | Official expectation | AWS CLI (checking) | U5, U7 |
| Amazon Bedrock AgentCore | AWS service | N3: List, read, and search through an MCP gateway and AWS Lambda | Official expectation (the U7 example architecture) | None (the reader is the Lambda on the AgentCore side. The MCP client patterns are not checked in this repository) | U7 |
| Amazon SageMaker | AWS service | E1: Read as machine learning data | Official expectation | AWS CLI (checking) | U5, U10 |
| Amazon EMR Serverless | AWS service | N1, E1: Spark jobs | Official expectation | None | U6 |
| Amazon Redshift and Amazon OpenSearch Service | AWS service | E1: Analytics and log analytics | Official expectation (an example in the NetApp blog; not in the AWS documentation, U6) | None | U10 |
| AWS Lambda | AWS service | N7, E3: Processing arriving files, reading shared data | Official expectation | AWS CLI (checking behavior) | U6, U5 |
| Amazon CloudFront | AWS service | N6: HLS video delivery | Official expectation | None | U6 |
| AWS Transfer Family | AWS service | N4: SFTP, FTPS, and FTP hand-off to outside parties. The prerequisites (ONTAP 9.17.1 or later, alias only) and the constraints (rename and append unsupported, an access point with a VPC network origin is refused) are in [N4 of Use cases](use-cases.en.md#expected-use-cases-for-people-starting-with-fsx-for-ontap) (U9). An access point with an internet origin worked | Official expectation. Rename, append and the VPC-origin refusal were reproduced on 2026-12-05 ([record](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)). A 5.5 GiB upload succeeded on an internet origin (once, [2026-12-06 record](../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md)). The boundary of the size limits can be looked up from the Playbook's [locator of verification results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) (in Japanese) | OpenSSH `sftp` (one run per operation) | U6, U9 |
| Amazon S3 general purpose bucket | AWS service | N5, E4a, E4b: Server-side copy (`CopyObject`, `UploadPartCopy`) | Official expectation. Bucket to volume was run in this repository's checks. Volume to bucket succeeded on 2026-11-27 and returned `AccessDenied` in the 2027-01-01 re-run ([2027-01-01 record](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.en.md)) | AWS CLI, s5cmd, rclone | U8, Playbook, Record |
| S3 Batch Operations | AWS service | E4a, E4b: Jobs for bulk copy | Official expectation, plus a [Playbook record](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md) (Japanese) | None (not run in this repository's checks) | Playbook |
| Dremio Cloud | External product | E8a: Reads, and writes results back | Official expectation (Dremio's own blog, with nearly the same content as the NetApp blog) | None | U11, U12 |
| Snowflake | External product | E8b: An external table. Checked 2026-05; reads worked. Conditions in [the E8 notes of Use cases](use-cases.en.md#expected-use-cases-for-people-already-running-fsx-for-ontap) | Public case (the author's article, one environment) | None | U13 |
| Databricks | External product | E8c: Checked 2026-05; only partly worked. Conditions in [the E8 notes of Use cases](use-cases.en.md#expected-use-cases-for-people-already-running-fsx-for-ontap) | Public case (the author's article, one environment) | None | U14 |
| Apps that use file paths | App | N8: Provide file paths to apps that cannot use the S3 API. The first choice is an NFS or SMB mount ([per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | No source. Mount and basic operations checked | Mountpoint for Amazon S3, rclone mount | Record |
| Transfer and streaming products | External product | E9: File Mover Express (open source from awslabs), LucidLink Connect. Users' problems and what was checked are in the [per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap) | No source. File Mover Express checked on 2026-12-06 (uploads failed) | Each product (manual checklist) | tool-facts, U20, U21 |

The name of Amazon Quick is Quick Suite in U5, and AWS Quick and Quick Sight in U7. I did not confirm whether these are the same service at different times.

## What each client tool is involved in

Each tool's users' problem, what was checked, and the constraints are in [Client tool results](tool-results.en.md). This table is for looking up which uses and integration targets each tool is involved in. In the table, symbols that start with N or E are the use case IDs of [Use cases](use-cases.en.md), and symbols that start with U are source IDs.

| Tool | Integrations and use cases | Related operations run (not a test of the use case) | Pattern |
|---|---|---|---|
| AWS CLI | Loading and checking data (N1 SQL analysis, N2 RAG, N7 serverless processing, E1 adding analytics and AI readers, E3 reading shared data), requesting server-side copies (N5, E4a, E4b; the FSx for ONTAP User Guide procedure uses it, U16) | List, get, put, multipart, delete, server-side copy, listing and aborting incomplete multipart uploads | [patterns/ingest/aws-cli](../patterns/ingest/aws-cli/README.en.md) |
| s5cmd | Putting many files into the volume in bulk (E6 parallel transfer of many files, [per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | List, get, put, delete, server-side copy. A bulk put of 5,000 files (performance not measured) | [patterns/ingest/s5cmd](../patterns/ingest/s5cmd/README.en.md) |
| rclone | Migrating and syncing from other storage onto the volume (E7 sync with other clouds and storage, [per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap)). rclone mount mounts it from clients | List, get, put, delete, server-side copy, change detection in `sync`, rclone mount operations, a direct copy from a public Google Cloud Storage bucket. A server-side copy from a bucket to the access point needed `--s3-storage-class FSX_ONTAP` (`STANDARD` for the reverse; copies from a local directory or another cloud succeeded with no setting) | [patterns/ingest/rclone](../patterns/ingest/rclone/README.en.md) |
| Mountpoint for Amazon S3 | Compute set up for S3 reads data produced on the NAS side (N8 providing a file path) | Mount by alias and by ARN, new writes, reads, overwrite and delete with `--allow-overwrite --allow-delete` | [patterns/streaming/mountpoint-for-amazon-s3](../patterns/streaming/mountpoint-for-amazon-s3/README.en.md) |
| MCP clients (Kiro, Claude Desktop, Microsoft Copilot Studio) | List, read, and search from an AI client (a setup close to N3) | None (no source) | [patterns/mcp](../patterns/mcp/kiro/README.en.md) |
| Transfer and streaming products | E9 file transfer and streaming products | None (the user fills in a manual checklist) | [checklists/vendor](../checklists/vendor/file-mover-express/CHECKLIST.en.md) |

## How to choose an entry from the integration target

For each integration target, the entry falls into one of three kinds. All five paths to an access point are in [How to choose a path in the use cases](use-cases.en.md#how-to-choose-a-path-to-the-access-point). These three correspond to three of those five. The use cases table is the source of truth for choosing among the five paths. The checks to make when choosing a tool, and the table of failures, are in [How to choose](how-to-choose.en.md), which is their source of truth. The table in this section is the source of truth for the entries seen from the integration target.

| Entry | Fits when | Constraint |
|---|---|---|
| The service reads the access point directly | The target supports the S3 API (Athena, Glue, Bedrock Knowledge Bases, and others) | Stay within the S3 operations the access point supports. Per-target settings are needed (for example the Snowflake stage) |
| Move to a bucket with a client tool, then let the target read it | The target assumes a bucket, or bucket features (lifecycle, event notifications) are needed | Two copies of the data exist. Only the content is copied; owner, mode, and modification time became the destination's settings and the copy time (a Playbook measurement, file system user root only). Copy stays within one Region (U8) |
| Mount the volume over NFS or SMB | An app that uses file paths reads and writes | Needs network reachability from the client to the volume and permission to mount. From clients that NFS and SMB cannot reach, or from compute set up for S3, mounting the access point with rclone mount or Mountpoint is another form ([per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap)) |

Specifications and limits are first-hand information in the Playbook [constraints note (Japanese)](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md). They are not copied here.
