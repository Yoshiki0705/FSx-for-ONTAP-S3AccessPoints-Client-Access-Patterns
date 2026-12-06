# Use cases: where S3 Access Points and client tools are used

🌐 **Language**: [日本語](use-cases.md) | **English**

> **Classification**: The use cases on this page are expectations collected from public documents and articles. Sources were read on 2026-11-25 (Japan time). What was run on real hardware is limited to the range in which four client tools (AWS CLI, s5cmd, rclone, Mountpoint for Amazon S3) work against S3 Access Points, recorded in the [2026-11-24 record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md) and the [2026-11-27 record](../benchmarks/records/2026-11-27-client-tools-additional.en.md). Performance, cost, and operational checks of the use cases themselves are not included.

When S3 Access Points are attached to an Amazon FSx for NetApp ONTAP (FSx for ONTAP below) volume, files placed over NFS or SMB can be read and written through the S3 API. This page sorts how that is used from three sides: how S3 is used on on-premises ONTAP, the use cases of people starting with FSx for ONTAP, and the use cases of people already running it. Which use case involves which client tool is shown in the [integration map](integrations-map.en.md).

## Evidence classes

| Class | Meaning | Handling |
|---|---|---|
| Public case | A third party or the author published the result of trying it in a real environment | State the source's environment and date. Do not write that other environments behave the same |
| Official expectation | An AWS or NetApp document, blog, or example architecture describes the use case as an expectation | Write "is expected", not "works" |
| No source | A use with no published source, suggested by the operations that were checked (`candidate`) | Write no numbers. Keep it "no source" until checked |

The use case tables have a "Related operations run" column. It is not a test of the use case. It names only the operations whose behavior was checked in the 2026-11-24 record. The use cases themselves (performance, operation, consistency) were not measured.

An official expectation is not a basis for adoption, procurement, or audit. The classes differ by product because the kind of public evidence differs, not as a ranking of products.

## How S3 is used on on-premises ONTAP

On-premises ONTAP has had a feature that presents a volume as an S3 bucket (an S3 NAS bucket) since ONTAP 9.12.1. The use cases NetApp's documents list are below. This is a different feature from FSx for ONTAP S3 Access Points. It is here as a reference for how the same S3 idea has been used on-premises. No published adoption case was found in the 2026-11-25 search of NetApp documents, technical reports, and blogs.

| # | Use case | Content | Evidence class | Source |
|---|---|---|---|---|
| 1 | Analyze NAS data with S3 clients | NAS clients write data and S3 clients read it. Analytics, BI, machine learning, and optical character recognition are given as examples | Official expectation | U1, U2 |
| 2 | A home for apps that read and write over both NAS and S3 | Apps such as Spark and Kafka that read and write the same data over both protocols | Official expectation | U2 |
| 3 | Training data for machine learning | A pipeline example that places prepared data in an ONTAP NAS bucket and selects ONTAP S3 as the training destination. Not checked on FSx for ONTAP | Official expectation | U4 |
| 4 | Dual NFS and S3 access (Cloud Volumes ONTAP) | Data scientists use NFS, and other users or apps use S3, for the same data | Official expectation | U3 |

On-premises ONTAP FabricPool, which moves inactive data to a bucket, is a separate feature. An S3 NAS bucket cannot be a FabricPool tier target (U2). U1 lists tiering from FabricPool to a regular ONTAP S3 bucket.

An S3 NAS bucket differs from a regular bucket in some behaviors. NetApp's document lists versioning, lifecycle, and the Object Lock read operations among the unsupported items, and says multipart upload is supported from ONTAP 9.16.1 under a condition (U2). The range supported by FSx for ONTAP S3 Access Points is decided separately and is in the Playbook [constraints note (Japanese)](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md). Do not treat the two as the same feature.

## Expected use cases for people starting with FSx for ONTAP

"Starting" means people about to adopt FSx for ONTAP, or people who want to fix their S3-side requirements before adopting it.

| # | Use case | Content | Evidence class | Related operations run (not a test of the use case) | Client tools involved | Source |
|---|---|---|---|---|---|---|
| N1 | SQL analysis of file-share data | Query files on NFS or SMB with Amazon Athena and the AWS Glue Data Catalog | Official expectation | No | AWS CLI (loading and checking data) | U6 |
| N2 | RAG over a document share | Amazon Bedrock Knowledge Bases reads documents placed on the share. Permissions collapse into the one file system user of the access point (U9). How updates are picked up (for example re-running a sync) is not stated in the sources and is not confirmed | Official expectation | No | AWS CLI (loading and checking documents) | U6, U5 |
| N3 | AI analysis of EDA logs | An example architecture where Amazon Quick and Amazon Bedrock AgentCore read simulation logs written over NFS | Official expectation (the U7 example architecture) | No | None (the services read directly) | U7 |
| N4 | SFTP hand-off to outside parties | Connect an AWS Transfer Family SFTP, FTPS, or FTP endpoint to the volume behind an access point. U9 lists the prerequisites: ONTAP 9.17.1 or later; the file system and the access point in the same Region and account; the alias only (no ARN); rename and append unsupported (uploads through a temporary file name, as WinSCP does by default, fail). Transfer Family calls from outside your VPC, so an access point with a VPC network origin is refused. The setup in this check (VPC origin) cannot be used as is | Official expectation | SFTP operations (one run each). Rename, upload-then-rename and append failed, and a VPC origin was refused ([record](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)) | None (Transfer Family calls the API) | U6, U9 |
| N5 | Initial load from a bucket into a volume | Copy a partner bucket's data into the volume without mounting it | Official expectation | Copy from bucket to volume (AWS CLI, s5cmd, rclone) | AWS CLI, s5cmd, rclone | U8 |
| N6 | Video streaming delivery | Deliver HLS video from the volume with Amazon CloudFront | Official expectation | No | None | U6 |
| N7 | Serverless processing of arriving files | AWS Lambda generates thumbnails, extracts text from documents, or transcribes audio | Official expectation | No | AWS CLI (checking behavior) | U6 |
| N8 | Provide a file path to apps that cannot use the S3 API | Present the access point as a file path to an app that does not assume the S3 API. No public material describing this use was found (searched on 2026-12-06), and the AWS blog shows NFS or SMB mounts for file-based apps. This repository does not recommend it as a use ([basis](mountpoint-vs-s3-access-points.en.md#is-there-a-basis-for-using-mountpoint-on-fsx-for-ontap-data)) | No source | Mountpoint mount and basic operations only (compatibility record) | Mountpoint for Amazon S3 | Record |

People starting out face a first choice about where the data lives: keep the volume as the source and read it through the access point, or keep the bucket as the source and copy only what is needed into the volume. N5 is the entry to the second.

## Expected use cases for people already running FSx for ONTAP

"Already running" means NFS or SMB apps are using the volume. The center is adding readers without changing the existing apps.

| # | Use case | Content | Evidence class | Related operations run (not a test of the use case) | Client tools involved | Source |
|---|---|---|---|---|---|---|
| E1 | Add analytics and AI readers to existing NAS data | Apps stay on NFS or SMB while Amazon SageMaker, Amazon Athena, AWS Glue, and others read the same data | Official expectation | No | AWS CLI | U5, U10 |
| E2 | S3 use of data moved from on-premises ONTAP | Connect S3 readers through an access point to data moved to FSx for ONTAP with SnapMirror | Official expectation (two blogs, from NetApp and Dremio, with nearly the same content) | None | None | U10, U11, U12 |
| E3 | Serverless and container apps read shared data | Read configuration files, reference data, content, and model files through the S3 API | Official expectation | No | AWS CLI | U5 |
| E4a | Server-side copy from bucket to volume | Load bucket data into the volume (for example from a partner's bucket) | Official expectation (U8) | Bucket-to-volume copy (3 tools) | AWS CLI, s5cmd, rclone | U8, Record |
| E4b | Server-side copy from volume to bucket | Move to an archive storage class, use bucket features (lifecycle, event notifications), or export to another team's bucket. The archive, lifecycle, and event notification examples are in the Playbook note, not in U8 | Official expectation (U8 for the copy itself; the Playbook [note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md) (Japanese) for the uses) | Volume to bucket copy (four copy methods, 2026-11-27). The Playbook also has a measurement record | AWS CLI, s5cmd, rclone (rclone needs `--s3-storage-class STANDARD`) | U8, record, Playbook |
| E5 | Backup, sync, and ingest from scheduled jobs | A cron or scheduled job syncs volume files with a bucket or other storage. The access point does not support S3 event notifications, so detecting updates means running on a schedule (U15, U13). An ingest path that synthesizes notifications can report healthy while notifications are dropped, so monitor it by comparing object counts with loaded rows (U13, the author's one environment) | No source ([recheck](#rechecking-the-no-source-use-cases)) | List, get, put, delete (once each). Scheduled runs not measured | AWS CLI, s5cmd, rclone | Record |
| E6 | Parallel transfer of many files | Transfer many files in parallel | No source ([recheck](#rechecking-the-no-source-use-cases)) | Get and put of one file at a time. Parallel transfer not measured | s5cmd, AWS CLI | Record |
| E7 | Sync with other clouds and storage | rclone syncs between multiple backends | No source ([recheck](#rechecking-the-no-source-use-cases)) | rclone list, get, put, delete (one backend only) | rclone | Record |
| E8a | Dremio reads the access point | Reads, and writes results back | Official expectation (Dremio's own blog, with nearly the same content as the NetApp blog) | None | None | U11, U12 |
| E8b | Snowflake reads the access point | Checked 2026-05; reads worked. Conditions in note E8-b | Public case (the author's article, one environment) | None | None | U13 |
| E8c | Databricks reads the access point | Checked 2026-05; only partly worked. Conditions in note E8-c | Public case (the author's article, one environment) | None | None | U14 |

The three E8 rows follow the same order of items: when and where it was checked, what worked, what did not, and how each vendor's own documentation treats it. The classes differ by the kind of public evidence, not by product merit.

- Note E8-a (Dremio): no validation is described. The blogs describe reading and writing results back to an FSx for ONTAP S3 bucket as an architecture. How each vendor's documentation treats it was not confirmed (U11, U12).
- Note E8-b (Snowflake): checked 2026-05 (Standard edition, ap-northeast-1, ONTAP 9.17.1). Reads worked when the stage set `AWS_ACCESS_POINT_ARN`; without it LIST worked and SELECT failed. The access point checked had an internet network origin; a Snowflake SaaS cannot use an access point with a VPC origin (U13). The article itself says Snowflake does not document this as a supported configuration.
- Note E8-c (Databricks): checked 2026-05 (DBR 17.3 LTS, ap-northeast-1). Direct reads with an instance profile and boto3 worked only on a Dedicated cluster inside a Databricks customer-managed VPC (Databricks' term) that is the same VPC as the file system; in a Databricks-managed VPC with VPC peering it timed out on read. Only the driver node was checked; Spark executors were not. This path sits outside Unity Catalog governance (PoC use). For a Unity Catalog external location, the author's 2026-05-26 addendum says the `access_point` field was never generally available and was removed from the documentation, and that the partial success is best read as an unsupported side effect. The staging path that the top of U14 recommends (using FPolicy) cannot be used, because FPolicy does not see writes through S3 Access Points (the 2026-09 correction in U13). How Databricks' own documentation treats it was not confirmed.
- Reading through an external product can change where data is processed and stored. For example, Snowflake COPY INTO makes a copy in Snowflake-managed storage, and Cortex cross-region inference can route data to another Region (U13). An official expectation is not a basis for procurement.

| E9 | Commercial file transfer and streaming products | File Mover Express, LucidLink Connect, and LucidLink Suite use the access point | No source ([recheck](#rechecking-the-no-source-use-cases)) | No (the checklist is filled in by the user) | Commercial tools | tool-facts |

The server-side copy in E4 is not needed when the data is only handed to a service that can read the access point directly (Athena, Glue, Bedrock Knowledge Bases). The decision table is in the Playbook [server-side copy use cases](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md) (Japanese).

## Rechecking the no-source use cases

On 2026-12-06 I searched again, in AWS documentation and blogs, AWS re:Post, and each product's documentation, for the use cases marked "No source" (N8, E5, E6, E7, E9) and for the patterns that have no content yet (rclone mount, LucidLink, MCP clients). These were uses inferred from the operations I checked, not problems that users had described in public material.

First, about copies between a bucket and a volume. With server-side copy (U8), the data does not pass through the client that requests the copy. A caller that requests the copy is still needed. The FSx for ONTAP User Guide uses the AWS CLI (`aws s3api copy-object`, `aws s3 cp`, `aws s3 mv`) as that caller (U16). For large numbers of copies, the Playbook has a record of running them with S3 Batch Operations. The reason to use a client tool is to request copies, load data, and check it, not to relay the data.

| Use case | The use I had assumed | What public material shows | How this repository treats it |
|---|---|---|---|
| E5 Sync from scheduled jobs | A scheduled job copies volume files to a bucket | re:Post has a question about real-time sync from FSx for ONTAP to an S3 bucket (U19). In the Mycom case on the AWS blog, the second copy that had been kept in a bucket for analytics was dropped, and analytics now read the access point directly (U17). When a copy in a bucket is needed, AWS DataSync documents transfers between Amazon S3 and FSx for ONTAP (configured as an NFS or SMB location, U18) | Not recommended as a use. If the reader can read the access point directly, do not copy. If a bucket feature is needed, use server-side copy or AWS DataSync |
| E6 Parallel transfer of many files | Send many files in parallel with s5cmd | No public material found. For large numbers of copies between a bucket and a volume, the Playbook has a record of S3 Batch Operations | Not recommended as a use. The s5cmd results are kept as a compatibility record |
| E7 Sync with other clouds | Sync with storage in other clouds using rclone | No public material found. AWS DataSync documents transfers between other cloud storage and FSx for ONTAP (an agent is required, U18) | Not recommended as a use. The rclone results are kept as a compatibility record |
| E9 Transfer and streaming products | File Mover Express, LucidLink Connect, and LucidLink Suite use the access point | File Mover Express is open source software that awslabs publishes under Apache-2.0, for transfers between a local file system and an S3 bucket (U20). LucidLink Connect links objects in S3-compatible storage into a LucidLink filespace (U21). Neither product's documentation mentions FSx for ONTAP access points. I did not read the LucidLink Suite documentation this time | Stays "No source". The checklists stay, but this is not recommended as a use |
| N8, and mounting with rclone mount or LucidLink | Present the access point as a file path | As with Mountpoint, no public material found. The AWS blog shows NFS or SMB for file-based applications ([basis](mountpoint-vs-s3-access-points.en.md#is-there-a-basis-for-using-mountpoint-on-fsx-for-ontap-data)) | Not recommended as a use. If a file path is needed, mount the volume over NFS or SMB |
| MCP clients (Kiro, Claude Desktop) | Read access point files from an AI client | The AWS blog shows AWS Lambda reading the access point behind the Amazon Bedrock AgentCore MCP gateway (U7, N3). No material was found for running an S3 MCP server in a local AI client against an access point | Consider the N3 setup first. The pattern pages stay without content |

"Not recommended as a use" in this table does not mean that it does not work. It means that it does not connect to a problem shown in public material, so this repository cannot give users a reason to use it. If a real request is found, the table will be updated with the situation and the source.

## Splitting new and existing users

| Aspect | People starting out | People already running it |
|---|---|---|
| First question | Where does the data live (volume or bucket) | How to add readers without changing existing apps |
| Role of the access point | Build the entry for analytics, AI, and hand-off into the design from the start | Attach an entry for readers to an existing volume later |
| Where client tools appear | Initial load, checking behavior | Scheduled jobs, moves to and from buckets |
| Constraint to check first | The range of S3 operations the access point supports | How existing apps' writes appear to access-point reads |

The use cases of the two groups overlap. N5 and E4 are the same operation. The difference is whether it happens once at the start or repeatedly in operation.

## How to choose a path

There are five paths to the same data. Each has situations it fits and constraints.

| Path | Fits when | Constraint | Status (confirmed / documented / not confirmed / out of scope) |
|---|---|---|---|
| Use the access point directly through the S3 API | The reader supports the S3 API and can take an access point alias or ARN | Conditional writes (`If-None-Match`) are unsupported, and `aws s3 cp --no-overwrite` failed (U15). The only storage class is `FSX_ONTAP`. Other limits are in the [Playbook constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) | Confirmed (operations with 4 tools, 2026-11-24) |
| Mount the volume over NFS or SMB | The app assumes file paths. Renames or appends are needed | The host needs network reach to the volume and mount privileges | Confirmed (Playbook measurements: UNIX and NTFS volumes; SMB with a workgroup SVM and a Linux cifs client; see [results confirmed in other repositories](other-results.en.md)). Not measured in this repository |
| Present it as a file path with Mountpoint for Amazon S3 | No public material describes this use. For apps that use file paths, consider the NFS or SMB mount above first. If the primary copy is in a bucket, mount the bucket with Mountpoint | Overwrite, append, and delete are off by default. Rename is not supported on general purpose buckets (S3 Express One Zone only; Mountpoint SEMANTICS.md). Even without overwrite enabled, an upload by another client after the existence check can be replaced | Confirmed (2026-11-24, [record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md)) |
| Copy server-side to a bucket | Bucket features are needed, or the source of truth is the bucket | Two copies of the data exist. Only the content is carried over; owner, mode, and modification time became the destination's settings and the copy time (a Playbook measurement, file system user root only; not measured for other users). Copy stays within one Region (U8). Copies between file systems (including FSx for OpenZFS) are in U8 but outside this repository | Confirmed (bucket to volume with 3 tools, 2026-11-24). Volume to bucket is in the Playbook record |
| Replicate or migrate with SnapMirror or AWS DataSync | Volume-level replication, or a migration that keeps attributes | Not covered, because this repository is about client tools | Out of scope |

A comparison by axis is in [Mountpoint and S3 Access Points](mountpoint-vs-s3-access-points.en.md) and [How to choose](how-to-choose.en.md).

## How to choose a network origin

You choose a network origin when you create an access point. The two options each fit certain situations and have constraints.

| Origin | Fits when | Constraint | Status |
|---|---|---|---|
| VPC | Clients inside your own VPC use it | Services that call from outside your VPC (Snowflake, AWS Transfer Family) cannot use an access point with this origin (U13, U9) | Confirmed (used inside the VPC from the EC2 instance in this check) |
| Internet | Services that call from outside your VPC use it | It is not a public entry point; IAM, the access point policy, and the file system user's permissions are the controls. U9 says the traffic stays on the AWS backbone. Choose a least-privilege user, not root | Documented (U9, U13). Not confirmed in this check |

## Source list

All sources were read on 2026-11-25 (Japan time), except U16 to U21, whose dates are in each row.

| ID | Source | URL |
|---|---|---|
| U1 | NetApp: ONTAP S3 primary use cases | https://docs.netapp.com/us-en/ontap/s3-config/use-cases.html |
| U2 | NetApp: Learn about ONTAP S3 multiprotocol support | https://docs.netapp.com/us-en/ontap/s3-multiprotocol/ |
| U3 | NetApp: Solution technology (dual NFS and S3 access) | https://docs.netapp.com/us-en/netapp-solutions-ai/data-analytics/cdm-fod-solution-technology.html |
| U4 | NetApp: Solution Overview (AI pipeline) | https://docs.netapp.com/us-en/netapp-solutions-ai/infra/ai-pipeline-solution-overview.html |
| U5 | AWS News Blog: Amazon FSx for NetApp ONTAP now integrates with Amazon S3 | https://aws.amazon.com/blogs/aws/amazon-fsx-for-netapp-ontap-now-integrates-with-amazon-s3-for-seamless-data-access/ |
| U6 | FSx for ONTAP User Guide: Using access points with AWS services | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/using-access-points-with-aws-services.html |
| U7 | AWS Storage Blog: Enable zero-copy access to AWS services on Amazon FSx for NetApp ONTAP with Amazon S3 Access Points | https://aws.amazon.com/blogs/storage/enable-zero-copy-access-to-aws-services-on-amazon-fsx-for-netapp-ontap-with-amazon-s3-access-points/ |
| U8 | AWS What's New: server-side copy between S3 buckets and FSx file systems | https://aws.amazon.com/about-aws/whats-new/2026/11/s3-access-points-server-side-copy-fsx/ | <!-- allow:naming: verbatim page title -->
| U9 | AWS Transfer Family User Guide: FSx for NetApp ONTAP | https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html |
| U10 | NetApp blog: Simplify data access with S3 Access Points for FSx for ONTAP | https://www.netapp.com/blog/data-access-s3-access-points-fsx-ontap/ |
| U11 | NetApp blog: Unlock AI insights with ONTAP and S3 access points | https://www.netapp.com/blog/ai-insights-ontap-s3-access-points-dremio/ |
| U12 | Dremio blog: From file systems to AI insights | https://www.dremio.com/blog/from-file-systems-to-ai-insights-dremio-cloud-amazon-fsx-for-netapp-ontap/ |
| U13 | The author's validation article: Snowflake and S3 Access Points | https://dev.to/aws-builders/snowflake-and-fsx-for-ontap-s3-access-points-from-access-denied-to-working-external-tables-9k8 |
| U14 | The author's validation article: Databricks and S3 Access Points (includes the 2026-05 check and the 2026-05-26 addendum) | https://dev.to/aws-builders/databricks-and-fsx-for-ontap-s3-access-points-a-layer-by-layer-validation-of-observed-boundaries-p4d |
| U15 | FSx for ONTAP User Guide: Access point compatibility | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html |
| U16 | FSx for ONTAP User Guide: Copying a file from an Amazon S3 bucket using an S3 access point (viewed on 2026-12-06) | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/copy-object-bucket-to-ap.html |
| U17 | AWS Storage Blog: How Mycom optimized its SaaS data fabric with Amazon S3 Access Points and Amazon FSx for NetApp ONTAP (posted 2026-11-17, viewed on 2026-12-06) | https://aws.amazon.com/blogs/storage/how-mycom-optimized-its-saas-data-fabric-with-amazon-s3-access-points-and-amazon-fsx-for-netapp-ontap/ |
| U18 | AWS DataSync User Guide: Where can I transfer my data with AWS DataSync? (viewed on 2026-12-06) | https://docs.aws.amazon.com/datasync/latest/userguide/working-with-locations.html |
| U19 | AWS re:Post: Real time sync from FSx ONTAP to s3 (question, viewed on 2026-12-06) | https://repost.aws/questions/QUcxjn8UNBQbifNgx8RA2CWg/real-time-sync-from-fsx-ontap-to-s3 | <!-- allow:naming: verbatim page title -->
| U20 | README of awslabs/filemoverexpress (viewed on 2026-12-06) | https://github.com/awslabs/filemoverexpress |
| U21 | LucidLink: LucidLink Connect Overview (viewed on 2026-12-06) | https://support.lucidlink.com/hc/en-us/articles/49404760111757-LucidLink-Connect-Overview |
| Record | This repository's 2026-11-24 real-environment check | [2026-11-24-client-tools-stage3.en.md](../benchmarks/records/2026-11-24-client-tools-stage3.en.md) |
| tool-facts | This repository's tool fact check | [tool-facts.en.md](tool-facts.en.md) |

## Premises for reading

- A system that is not in the table is not necessarily unsupported.
- The Snowflake and Databricks setups come from the author's validation posts on one environment each. This table does not cover whether each vendor's own documentation lists an FSx for ONTAP access point as a supported configuration.
- The sources list only documents that were opened and read.
