# Use cases: where S3 Access Points and client tools are used

🌐 **Language**: [日本語](use-cases.md) | **English**

> **Classification**: The use cases on this page are expectations collected from public documents and articles, not what was checked on real hardware. Performance, cost, and operational checks of the use cases themselves are not included.

When S3 Access Points are attached to an Amazon FSx for NetApp ONTAP (FSx for ONTAP below) volume, files placed over NFS or SMB can be read and written through the S3 API. This page is for looking up whether your use case (analytics, RAG, SFTP hand-off, copies to and from a bucket, scheduled jobs, and others) is an expected one, and whether that expectation rests on a public case or an official expectation. The results and constraints per client tool are in [Client tool results](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap).

The Playbook is another repository that holds the specifications and limits of FSx for ONTAP S3 Access Points and the selection judgments ([Adoption-Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook)). This page does not copy the Playbook's statements; it links to them.

| What you want to know | Section to read |
|---|---|
| Which uses are expected, and whether each rests on a public case or an official expectation | [Expected use cases for people starting with FSx for ONTAP](#expected-use-cases-for-people-starting-with-fsx-for-ontap), [Expected use cases for people already running FSx for ONTAP](#expected-use-cases-for-people-already-running-fsx-for-ontap), [Evidence classes](#evidence-classes-and-how-far-the-tables-can-support-a-decision) |
| What new and existing users decide first | [What new and existing users decide first](#what-new-and-existing-users-decide-first) |
| Which path to take to the access point (S3 API, NFS and SMB, Mountpoint, copy to a bucket) | [How to choose a path to the access point](#how-to-choose-a-path-to-the-access-point) |
| Which network origin (where the access point can be used from; you choose a VPC or the internet when you create it) to choose when a service outside your VPC (Transfer Family, Snowflake) is involved | [How to choose between a VPC origin and an internet origin](#how-to-choose-between-a-vpc-origin-and-an-internet-origin) |
| What was checked for your tool (AWS CLI, s5cmd, rclone, rclone mount, Mountpoint, File Mover Express, LucidLink), and what its constraints are | [Client tool users and collecting data on FSx for ONTAP](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap). The checks to make when choosing a tool are in [How to choose](how-to-choose.en.md) |
| Cleaning up incomplete multipart uploads | Use case E5 below and the [cleanup steps](../patterns/ingest/aws-cli/README.en.md) |
| Whether a client tool is involved with the AWS service or product you want to use | [Integration map](integrations-map.en.md) |
| Whether an item you have not checked (SMB, 50 GiB, Athena, and others) has been checked in another repository | [Results confirmed in other repositories](other-results.en.md) |
| How on-premises ONTAP S3 NAS buckets differ from S3 Access Points (reference) | [How on-premises S3 NAS buckets differ from S3 Access Points](#how-on-premises-s3-nas-buckets-differ-from-s3-access-points) |

## Evidence classes and how far the tables can support a decision

Sources were read on 2026-11-25 (Japan time; the dates for U16 to U28 are in each row of the source list). What was run on real hardware is the operations of AWS CLI, s5cmd, rclone, rclone mount, Mountpoint for Amazon S3, File Mover Express, and SFTP through Transfer Family against access points. Each operation was run once on one setup, and the records run from 2026-11-24 to 2026-12-21 (the list of records is in the paragraph before the [per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap)).

| Class | Meaning | Handling |
|---|---|---|
| Public case | A third party or the author published the result of trying it in a real environment | State the source's environment and date. Do not write that other environments behave the same |
| Official expectation | An AWS or NetApp document, blog, or example architecture describes the use case as an expectation | Write "is expected", not "works" |
| No source | A use with no published source, suggested by the operations that were checked (`C`, unconfirmed) | Write no numbers. Keep it "no source" until checked |

The use case tables have a "Related operations run" column. It is not a test of the use case. It names only the operations whose behavior was checked in this repository's records. The use cases themselves (performance, operation, consistency) are not covered. Even where the column says "No", the behavior of integration targets such as Athena, Glue, Lambda, and Snowflake is gathered in [results confirmed in other repositories](other-results.en.md), for the ones that the Playbook and other Spokes (other repositories that each cover one theme and use the Playbook as their entry; this repository is the Spoke for client tools) have records for. The Playbook's [locator of verification results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) (in Japanese) also points to where the records are.

An official expectation is not a basis for adoption, procurement, or audit. The classes differ by product because the kind of public evidence differs, not as a ranking of products.

## Expected use cases for people starting with FSx for ONTAP

"Starting" means people about to adopt FSx for ONTAP, or people who want to fix their S3-side requirements before adopting it.

| # | Use case | Content | Evidence class | Related operations run (not a test of the use case) | Client tools involved | Source |
|---|---|---|---|---|---|---|
| N1 | SQL analysis of file-share data | Query files on NFS or SMB with Amazon Athena and the AWS Glue Data Catalog | Official expectation | No | AWS CLI (loading and checking data) | U6 |
| N2 | RAG over a document share | Amazon Bedrock Knowledge Bases reads documents placed on the share. Reads through the access point are evaluated with the permissions of the one file system user set on the access point (the user whose file permissions ONTAP uses to evaluate access; a UNIX user for a UNIX volume, a Windows user for an NTFS volume) ([Managing access point access](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/s3-ap-manage-access-fsxn.html)). How updates are picked up (for example re-running a sync) is not stated in the sources and is not confirmed | Official expectation | No | AWS CLI (loading and checking documents) | U6, U5 |
| N3 | AI analysis of EDA logs | An example architecture where Amazon Quick and Amazon Bedrock AgentCore read simulation logs written over NFS | Official expectation (the U7 example architecture) | No | None (the services read directly) | U7 |
| N4 | SFTP hand-off to outside parties | Connect an AWS Transfer Family SFTP, FTPS, or FTP endpoint to the volume behind an access point. Prerequisites (U9): ONTAP 9.17.1 or later. The file system and the access point in the same Region and account. The alias only (no ARN). Constraints: rename and append are unsupported, and an upload through a temporary file name, as WinSCP does by default, fails. Transfer Family calls from outside your VPC, so an access point with a VPC network origin is refused, and an access point with an internet origin worked | Official expectation | SFTP operations (one run each). Rename, upload-then-rename and append failed, and a VPC origin was refused ([2026-12-05 record](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)). Uploads of 1 MiB and 5.5 GiB succeeded on an internet origin (5.5 GiB once, [2026-12-06 record](../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md)). The boundary of the size limits can be looked up from the Playbook's [locator of verification results](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md) (in Japanese) | None (Transfer Family calls the API) | U6, U9 |
| N5 | Initial load from a bucket into a volume | Copy a partner bucket's data into the volume without mounting it | Official expectation | Copy from bucket to volume (AWS CLI, s5cmd, rclone) | AWS CLI, s5cmd, rclone | U8 |
| N6 | Video streaming delivery | Deliver HLS video from the volume with Amazon CloudFront | Official expectation | No | None | U6 |
| N7 | Serverless processing of arriving files | AWS Lambda generates thumbnails, extracts text from documents, or transcribes audio | Official expectation | No | AWS CLI (checking behavior) | U6 |
| N8 | Provide a file path to apps that cannot use the S3 API | Present the access point as a file path to an app that does not assume the S3 API. The first choice for apps that use file paths is an NFS or SMB mount, which is also what the AWS blog shows. rclone mount is an option for clients that NFS and SMB cannot reach, and Mountpoint for compute set up for S3 ([per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | No source | Mount and basic operations with Mountpoint and rclone mount | Mountpoint for Amazon S3, rclone mount | Record |

People starting out face a first choice about where the data lives: keep the volume as the source and read it through the access point, or keep the bucket as the source and copy only what is needed into the volume. N5 is the entry to the second.

## Expected use cases for people already running FSx for ONTAP

"Already running" means NFS or SMB apps are using the volume. The center is adding readers without changing the existing apps.

| # | Use case | Content | Evidence class | Related operations run (not a test of the use case) | Client tools involved | Source |
|---|---|---|---|---|---|---|
| E1 | Add analytics and AI readers to existing NAS data | Apps stay on NFS or SMB while Amazon SageMaker, Amazon Athena, AWS Glue, and others read the same data | Official expectation | No | AWS CLI | U5, U10 |
| E2 | S3 use of data moved from on-premises ONTAP | Connect S3 readers through an access point to data moved to FSx for ONTAP with SnapMirror | Official expectation (two blogs, from NetApp and Dremio, with nearly the same content) | None | None | U10, U11, U12 |
| E3 | Serverless and container apps read shared data | Read configuration files, reference data, content, and model files through the S3 API | Official expectation | No | AWS CLI | U5 |
| E4a | Server-side copy from bucket to volume | Load bucket data into the volume (for example from a partner's bucket) | Official expectation (U8) | Bucket-to-volume copy (3 tools) | AWS CLI, s5cmd, rclone | U8, Record |
| E4b | Server-side copy from volume to bucket | Move to an archive storage class, use bucket features (lifecycle, event notifications), or export to another team's bucket. Source: the archive, lifecycle, and event notification examples are in the Playbook note, not in U8 | Official expectation (U8 for the copy itself; the Playbook [note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md) (Japanese) for the uses) | Volume to bucket copy (four copy methods, 2026-11-27). The 2027-01-01 re-run returned `AccessDenied` ([2027-01-01 record](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.en.md)). The Playbook also recorded `AccessDenied` for the same direction on 2026-12-21 | AWS CLI, s5cmd, rclone (rclone needs `--s3-storage-class STANDARD`) | U8, record, Playbook |
| E5 | Backup, sync, and ingest from scheduled jobs | A cron or scheduled job syncs volume files with a bucket or other storage. Constraints: the access point does not support S3 event notifications, so detecting updates means running on a schedule (U15). It does not support S3 Lifecycle either, so abort incomplete multipart uploads yourself (U15). The cleanup steps are in the [AWS CLI guide](../patterns/ingest/aws-cli/README.en.md), and the result on real hardware is in the [2026-12-21 record](../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.en.md) | No source ([per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | List, get, put, delete (once each). Four `rclone sync` runs from a local directory. Listing and aborting 2 incomplete uploads (once each). Scheduled runs such as cron were not measured | AWS CLI, s5cmd, rclone | U15, Record |
| E6 | Parallel transfer of many files | Transfer many files in parallel | No source ([per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | A bulk put of 5,000 files of 4 KiB and 20 files of 64 MiB with s5cmd at the default concurrency; counts and SHA-256 matched over NFS (once, 2026-12-06). Comparisons at other concurrency levels and performance were not measured | s5cmd, AWS CLI | Record |
| E7 | Sync with other clouds and storage | rclone syncs between multiple backends | No source ([per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | rclone list, get, put, delete, and sync from a local directory and from a public Google Cloud Storage bucket (7 files) (two kinds of source, once each). Migrations with many files and large files were not measured | rclone | Record |
| E8a | Dremio reads the access point | Reads, and writes results back | Official expectation (Dremio's own blog, with nearly the same content as the NetApp blog) | None | None | U11, U12 |
| E8b | Snowflake reads the access point | Checked 2026-05; reads worked. Conditions in note E8-b | Public case (the author's article, one environment) | None | None | U13 |
| E8c | Databricks reads the access point | Checked 2026-05; only partly worked. Conditions in note E8-c | Public case (the author's article, one environment) | None | None | U14 |
| E9 | File transfer and streaming products | File Mover Express and LucidLink Connect use the access point | No source ([per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | File Mover Express 1.2.0: downloads succeeded and uploads failed with `InvalidStorageClass` (2026-12-06). LucidLink Connect was not tried (the checklist is filled in by the user) | Each product | tool-facts, U20, U21 |

The three E8 rows follow the same order of items: when and where it was checked, what worked, what did not, and how each vendor's own documentation treats it. The classes differ by the kind of public evidence, not by product merit.

- Note E8-a (Dremio): no validation is described. The blogs describe reading and writing results back to an FSx for ONTAP S3 bucket as an architecture. How each vendor's documentation treats it was not confirmed (U11, U12).
- Note E8-b (Snowflake): checked 2026-05 (Standard edition, ap-northeast-1, ONTAP 9.17.1). Reads worked when the stage set `AWS_ACCESS_POINT_ARN`; without it LIST worked and SELECT failed. The access point checked had an internet network origin; a Snowflake SaaS cannot use an access point with a VPC origin (U13). The article itself says Snowflake does not document this as a supported configuration. An ingest path where you build the notifications yourself (Snowflake's ingest mechanism) can report healthy while notifications are dropped, so monitor it by comparing object counts with loaded rows (U13).
- Note E8-c (Databricks): checked 2026-05 (DBR 17.3 LTS, ap-northeast-1). Direct reads with an instance profile and boto3 worked only on a Dedicated cluster inside a Databricks customer-managed VPC (Databricks' term) that is the same VPC as the file system; in a Databricks-managed VPC with VPC peering it timed out on read. Only the driver node was checked; Spark executors were not. This path sits outside Unity Catalog governance (PoC use). For a Unity Catalog external location, the author's 2026-05-26 addendum says the `access_point` field was never generally available and was removed from the documentation, and that the partial success is best read as an unsupported side effect. The staging path that the top of U14 recommends (using FPolicy) cannot be used, because FPolicy does not see writes through S3 Access Points (the 2026-09 correction in U13). How Databricks' own documentation treats it was not confirmed.
- Reading through an external product can change where data is processed and stored. For example, Snowflake COPY INTO makes a copy in Snowflake-managed storage, and Cortex cross-region inference can route data to another Region (U13). An official expectation is not a basis for procurement.

The server-side copy in E4 is not needed when the data is only handed to a service that can read the access point directly (Athena, Glue, Bedrock Knowledge Bases). The decision table is in the Playbook [server-side copy use cases](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md) (Japanese).

## What new and existing users decide first

| Aspect | People starting out | People already running it |
|---|---|---|
| First question | Where does the data live (volume or bucket) | How to add readers without changing existing apps |
| Role of the access point | Build the entry for analytics, AI, and hand-off into the design from the start | Attach an entry for readers to an existing volume later |
| Where client tools appear | Initial load, checking behavior | Scheduled jobs, moves to and from buckets |
| Constraint to check first | The range of S3 operations the access point supports | How existing apps' writes appear to access-point reads |

The use cases of the two groups overlap. N5 and E4 are the same operation. The difference is whether it happens once at the start or repeatedly in operation.

## How to choose a path to the access point

There are five paths to the same data. Each has situations it fits and constraints. This table is the source of truth for choosing among the five paths to the access point. The checks at the step of choosing a tool, and the table of failures, are in [How to choose](how-to-choose.en.md), which is their source of truth. When you choose an entry from the integration target's side, the three entries in the [integration map](integrations-map.en.md) are the source of truth. They correspond to three of the paths in this table: using the S3 API directly, copying to a bucket, and mounting over NFS or SMB.

"Confirmed" in the "Status" column of the tables means a record from real hardware exists. A record in this repository is `M` in the [confirmation levels](../README.en.md#confirmation-levels). A record in another repository was not re-run here, so it is not `M` and follows the classification at its link. "Documented" means it is stated only in official documentation (`D`), and "not confirmed" corresponds to `C`. "Out of scope" means this repository does not cover it.

| Path | Fits when | Constraint | Status (confirmed / documented / not confirmed / out of scope) |
|---|---|---|---|
| Use the access point directly through the S3 API | The reader supports the S3 API and can take an access point alias or ARN | Conditional writes (`If-None-Match`) are unsupported, and `aws s3 cp --no-overwrite` failed (U15). For storage classes, `STANDARD` failed with `InvalidStorageClass`, and no storage class and `FSX_ONTAP` succeeded (others were not measured). Other limits are in the [Playbook constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) | Confirmed (this repository's records: operations of AWS CLI, s5cmd, rclone, and File Mover Express, 2026-11-24 to 2026-12-21) |
| Mount the volume over NFS or SMB | The app assumes file paths. Renames or appends are needed | The host needs network reach to the volume and mount privileges | Confirmed (a record in another repository: Playbook measurements on UNIX and NTFS volumes; SMB with a workgroup SVM and a Linux cifs client). Not part of this repository's checks. Details in [results confirmed in other repositories](other-results.en.md) |
| Present it as a file path with Mountpoint for Amazon S3 or rclone mount | Use from Linux compute set up for S3 (Mountpoint) or from clients that NFS and SMB cannot reach (rclone mount). For apps that use file paths, consider the "Mount the volume over NFS or SMB" path first | Overwrite, append, and delete are off by default. Rename is not supported on general purpose buckets (S3 Express One Zone only; Mountpoint SEMANTICS.md). Even without overwrite enabled, an upload by another client after the existence check can be replaced | Confirmed (this repository's records: Mountpoint on 2026-11-24 and 2026-12-06, rclone mount on 2026-12-06; [2026-11-24 record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md)) |
| Copy server-side to a bucket | Bucket features are needed, or the source of truth is the bucket | Two copies of the data exist. Only the content is copied; owner, mode, and modification time became the destination's settings and the copy time (a Playbook measurement, file system user root only; not measured for other users). Copy stays within one Region (U8). Copies between file systems (including FSx for OpenZFS) are in U8 but outside this repository | Confirmed (this repository's records: bucket to volume with 3 tools on 2026-11-24, volume to bucket on 2026-11-27, 6 GiB in both directions on 2026-12-06; volume to bucket returned `AccessDenied` in the 2027-01-01 re-run ([2027-01-01 record](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.en.md))). The Playbook also has a record |
| Replicate or migrate with SnapMirror or AWS DataSync | Volume-level replication, or a migration that keeps attributes | Not covered, because this repository is about client tools | Out of scope |

A comparison by axis is in [Mountpoint and S3 Access Points](mountpoint-vs-s3-access-points.en.md) and [How to choose](how-to-choose.en.md).

## How to choose between a VPC origin and an internet origin

You choose a network origin (where the access point can be used from) when you create an access point. The two options each fit certain situations and have constraints.

| Origin | Fits when | Constraint | Status |
|---|---|---|---|
| VPC | Clients inside your own VPC use it | Services that call from outside your VPC (Snowflake, AWS Transfer Family) cannot use an access point with this origin (U13, U9) | Confirmed (used inside the VPC from the EC2 instance in this repository's checks. A listing from a Mac outside the VPC was refused (2026-11-27), and a listing and an upload from Transfer Family were also refused (2026-12-05). One setup, one run per operation) |
| Internet | Services that call from outside your VPC use it | It is not a public entry point; IAM, the access point policy, and the file system user's permissions are the controls. U9 says the traffic stays on the AWS backbone. Choose a least-privilege user, not root. If you add a policy to this access point that denies requests from outside the VPC by `aws:SourceVpc`, the services that call from outside the VPC are refused too (confirmed with Transfer Family, 2026-12-06) | Confirmed (this repository's records: operations from a Mac outside the VPC and from Transfer Family worked; 2026-11-27, 2026-12-05, 2026-12-06; one setup, one run per operation). Consistent with the statements in U9 and U13 |

## How on-premises S3 NAS buckets differ from S3 Access Points

This section is here so that you do not treat an S3 NAS bucket and S3 Access Points as the same feature. The range of operations you can use differs.

On-premises ONTAP has had a feature that presents a volume as an S3 bucket (an S3 NAS bucket) since ONTAP 9.12.1 (U2, read on 2026-11-25; versions can change, so check NetApp's current documents). The use cases NetApp's documents list are below. This is a different feature from FSx for ONTAP S3 Access Points. It is here as a reference for how the same S3 idea has been used on-premises. No published adoption case was found in the 2026-11-25 search of NetApp documents, technical reports, and blogs.

| # | Use case | Content | Evidence class | Source |
|---|---|---|---|---|
| 1 | Analyze NAS data with S3 clients | NAS clients write data and S3 clients read it. Analytics, BI, machine learning, and optical character recognition are given as examples | Official expectation | U1, U2 |
| 2 | A home for apps that read and write over both NAS and S3 | Apps such as Spark and Kafka that read and write the same data over both protocols | Official expectation | U2 |
| 3 | Training data for machine learning | A pipeline example that places prepared data in an ONTAP NAS bucket and selects ONTAP S3 as the training destination. Not checked on FSx for ONTAP | Official expectation | U4 |
| 4 | Dual NFS and S3 access (Cloud Volumes ONTAP) | Data scientists use NFS, and other users or apps use S3, for the same data | Official expectation | U3 |

On-premises ONTAP FabricPool, which moves inactive data to a bucket, is a separate feature. An S3 NAS bucket cannot be a FabricPool tier target (U2). U1 lists tiering from FabricPool to a regular ONTAP S3 bucket.

An S3 NAS bucket differs from a regular bucket in some behaviors. NetApp's document lists versioning, lifecycle, and the Object Lock read operations among the unsupported items, and says multipart upload is supported from ONTAP 9.16.1 under a condition (U2). The range supported by FSx for ONTAP S3 Access Points is decided separately and is in the Playbook [constraints note (Japanese)](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md). Do not treat the two as the same feature.

## Source list

All sources were read on 2026-11-25 (Japan time), except U16 to U28, whose dates are in each row. U19 is not used. "Record" means the records of this repository's real-hardware checks, named in the "Related operations run" column of each row.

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
| U20 | README of awslabs/filemoverexpress (viewed on 2026-12-06) | https://github.com/awslabs/filemoverexpress |
| U21 | LucidLink: LucidLink Connect Overview (viewed on 2026-12-06) | https://support.lucidlink.com/hc/en-us/articles/49404760111757-LucidLink-Connect-Overview |
| U22 | s5cmd README (viewed on 2026-12-06) | https://github.com/peak/s5cmd |
| U23 | AWS Storage Blog: Migrate data from Dropbox to Amazon S3 using Rclone (viewed on 2026-12-06) | https://aws.amazon.com/blogs/storage/migrate-data-from-dropbox-to-amazon-s3-using-rclone/ |
| U24 | rclone documentation: rclone mount (viewed on 2026-12-06) | https://rclone.org/commands/rclone_mount/ |
| U25 | LucidLink: LucidLink Connect FAQ (viewed on 2026-12-06) | https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ |
| U26 | LucidLink: Plans and pricing (viewed on 2026-12-06) | https://www.lucidlink.com/pricing |
| U27 | LucidLink: Access Filespace data through an S3 proxy (gateway) (viewed on 2026-12-06) | https://support.lucidlink.com/hc/en-us/articles/31125540936845-Access-Filespace-data-through-an-S3-proxy-gateway |
| U28 | rclone README (viewed on 2026-12-06) | https://github.com/rclone/rclone |
| Record | The entry to this repository's real-environment checks (2026-11-24; the records up to 2026-12-21 are listed in the paragraph before the per-tool results table) | [2026-11-24-client-tools-stage3.en.md](../benchmarks/records/2026-11-24-client-tools-stage3.en.md) |
| tool-facts | This repository's tool fact check | [tool-facts.en.md](tool-facts.en.md) |

## Premises for reading the tables

- A system that is not in the table is not necessarily unsupported.
- The Snowflake and Databricks setups come from the author's validation posts on one environment each. This table does not cover whether each vendor's own documentation lists an FSx for ONTAP access point as a supported configuration.
- The sources list only documents that were opened and read.
