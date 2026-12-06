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
| N8 | Provide a file path to apps that cannot use the S3 API | Present the access point as a file path to an app that does not assume the S3 API. The first choice for apps that use file paths is an NFS or SMB mount, which is also what the AWS blog shows. rclone mount is an option for clients that NFS and SMB cannot reach, and Mountpoint for compute set up for S3 ([collecting table](#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | No source | Mount and basic operations with Mountpoint and rclone mount | Mountpoint for Amazon S3, rclone mount | Record |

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
| E5 | Backup, sync, and ingest from scheduled jobs | A cron or scheduled job syncs volume files with a bucket or other storage. The access point does not support S3 event notifications, so detecting updates means running on a schedule (U15, U13). An ingest path that synthesizes notifications can report healthy while notifications are dropped, so monitor it by comparing object counts with loaded rows (U13, the author's one environment) | No source ([collecting table](#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | List, get, put, delete (once each). Scheduled runs not measured | AWS CLI, s5cmd, rclone | Record |
| E6 | Parallel transfer of many files | Transfer many files in parallel | No source ([collecting table](#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | Get and put of one file at a time. Parallel transfer not measured | s5cmd, AWS CLI | Record |
| E7 | Sync with other clouds and storage | rclone syncs between multiple backends | No source ([collecting table](#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | rclone list, get, put, delete (one backend only) | rclone | Record |
| E8a | Dremio reads the access point | Reads, and writes results back | Official expectation (Dremio's own blog, with nearly the same content as the NetApp blog) | None | None | U11, U12 |
| E8b | Snowflake reads the access point | Checked 2026-05; reads worked. Conditions in note E8-b | Public case (the author's article, one environment) | None | None | U13 |
| E8c | Databricks reads the access point | Checked 2026-05; only partly worked. Conditions in note E8-c | Public case (the author's article, one environment) | None | None | U14 |

The three E8 rows follow the same order of items: when and where it was checked, what worked, what did not, and how each vendor's own documentation treats it. The classes differ by the kind of public evidence, not by product merit.

- Note E8-a (Dremio): no validation is described. The blogs describe reading and writing results back to an FSx for ONTAP S3 bucket as an architecture. How each vendor's documentation treats it was not confirmed (U11, U12).
- Note E8-b (Snowflake): checked 2026-05 (Standard edition, ap-northeast-1, ONTAP 9.17.1). Reads worked when the stage set `AWS_ACCESS_POINT_ARN`; without it LIST worked and SELECT failed. The access point checked had an internet network origin; a Snowflake SaaS cannot use an access point with a VPC origin (U13). The article itself says Snowflake does not document this as a supported configuration.
- Note E8-c (Databricks): checked 2026-05 (DBR 17.3 LTS, ap-northeast-1). Direct reads with an instance profile and boto3 worked only on a Dedicated cluster inside a Databricks customer-managed VPC (Databricks' term) that is the same VPC as the file system; in a Databricks-managed VPC with VPC peering it timed out on read. Only the driver node was checked; Spark executors were not. This path sits outside Unity Catalog governance (PoC use). For a Unity Catalog external location, the author's 2026-05-26 addendum says the `access_point` field was never generally available and was removed from the documentation, and that the partial success is best read as an unsupported side effect. The staging path that the top of U14 recommends (using FPolicy) cannot be used, because FPolicy does not see writes through S3 Access Points (the 2026-09 correction in U13). How Databricks' own documentation treats it was not confirmed.
- Reading through an external product can change where data is processed and stored. For example, Snowflake COPY INTO makes a copy in Snowflake-managed storage, and Cortex cross-region inference can route data to another Region (U13). An official expectation is not a basis for procurement.

| E9 | File transfer and streaming products | File Mover Express and LucidLink Connect use the access point | No source ([collecting table](#client-tool-users-and-collecting-data-on-fsx-for-ontap)) | No (the checklist is filled in by the user) | Each product | tool-facts, U20, U21 |

The server-side copy in E4 is not needed when the data is only handed to a service that can read the access point directly (Athena, Glue, Bedrock Knowledge Bases). The decision table is in the Playbook [server-side copy use cases](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md) (Japanese).

## Client tool users and collecting data on FSx for ONTAP

The main use this repository covers is collecting data on an FSx for ONTAP volume from client tools through S3 Access Points, so that NFS and SMB users and tool users both work on the same data. The volume, not a copy in a bucket, holds the primary copy. A setup that keeps data collected over the S3 API as the primary copy on a volume is also in [S3-Burst-on-ONTAP-Files](https://github.com/Yoshiki0705/S3-Burst-on-ONTAP-Files).

Each tool has users with their own problems. The table below lists, for each tool, the problem described in its public material, the form it takes when the data is collected on FSx for ONTAP, what I had checked by 2026-12-06, and the constraints. The row order is not a ranking.

| Tool | Users' problem (source) | Form when collecting on FSx for ONTAP | What was checked | Constraints |
|---|---|---|---|---|
| AWS CLI | Loading and checking data from scripts. Requesting server-side copies (U16) | Loading, checking, and copying to and from a bucket | List, get, put, multipart, delete, and server-side copy ([2026-11-24 record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md)) | `--no-overwrite` fails. A put with `--storage-class STANDARD` fails with `InvalidStorageClass` ([2026-12-06 record](../benchmarks/records/2026-12-06-client-tools-aggregation.en.md)) |
| s5cmd | Transferring many files in parallel (U22) | Putting compute results or collected data into the volume in bulk | 5,000 of 4 KiB and 20 of 64 MiB with no errors. Counts and SHA-256 matched over NFS. `-n` skipped existing keys ([2026-12-06 record](../benchmarks/records/2026-12-06-client-tools-aggregation.en.md)) | A server-side copy from a source over 5 GiB failed ([2026-11-30 record](../benchmarks/records/2026-11-30-client-tools-followup.en.md)). Performance was not measured |
| rclone | Migrating and syncing between about 150 kinds of storage. The README's examples include S3-compatible object storage (Google Cloud Storage, Azure Blob Storage, Backblaze B2, Cloudflare R2, MinIO, Ceph, Wasabi), file sharing services (Google Drive, Microsoft OneDrive, Dropbox, Box), and protocols (SFTP, SMB, WebDAV, FTP, HDFS) (U28). The AWS blog has procedures for moving from Dropbox and from Google Drive to S3 (U23) | Moving data from the source straight onto the volume, not into a bucket | Sync and incremental sync from a local directory. The second run transferred 0; after one change, one addition, and one deletion it transferred 2 and deleted 1 ([2026-12-06 record](../benchmarks/records/2026-12-06-client-tools-aggregation.en.md)). A migration from Dropbox or similar itself was not tried | The source modification time goes into object metadata; NFS and SMB show the upload time. `check` cannot compare hashes. Server-side copy needs `--s3-storage-class FSX_ONTAP` |
| rclone mount | Using cloud storage as a drive from a client. `--vfs-cache-mode writes` supports normal file operations (U24) | Using the volume over HTTPS from clients that NFS and SMB cannot reach | Create, append, rewrite in the middle, rename, overwrite, and delete succeeded. Rename ran as a server-side copy inside the same access point followed by a delete ([2026-12-06 record](../benchmarks/records/2026-12-06-client-tools-aggregation.en.md)). Not tried from a client outside the VPC | `chmod` is not reflected. Symbolic links failed. Empty directories do not persist. Rename runs in two steps, and a failure midway can leave both names |
| Mountpoint for Amazon S3 | Reading large data at high throughput from many instances ([Mountpoint README](https://github.com/awslabs/mountpoint-s3/blob/main/README.md), AWS blogs) | Linux compute set up for S3 reads data produced on the NAS side | Mount, new writes, reads, and overwrite and delete with flags ([2026-11-24 record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md)) | By default no overwrite, append, or delete, and no rename. The documents do not say whether FSx for ONTAP access points are supported ([choosing between them](mountpoint-vs-s3-access-points.en.md)) |
| File Mover Express | Ingesting media from shooting and production sites with integrity checks. Sending automatically from hot folders (U20) | Putting footage straight onto the volume that editors use over SMB | Downloads succeeded. Uploads with 1.2.0 failed with `InvalidStorageClass` ([2026-12-06 record](../benchmarks/records/2026-12-06-client-tools-aggregation.en.md)) | It always sends a storage class with uploads and has no setting for `FSX_ONTAP`. As of 1.2.0 it cannot be used for ingest. The upstream proposal is [issue #224](https://github.com/awslabs/filemoverexpress/issues/224) |
| LucidLink Connect | Remote editors open large media without downloading it. Existing S3 data is linked into a filespace without copying (U21, U25) | Showing volume data produced on the NAS side to remote sites without copying | Not tried. It is an add-on for the Enterprise plan, priced by quote (U26) | Linked files are read-only; an overwritten file is stored in LucidLink's own format. If the source object changes, it cannot be read until it is relinked (U25). It suits data that rarely changes, such as finished media |
| LucidLink filespace on your own storage | Placing the filespace on the user's own object storage (U26; the Enterprise plan's Bring your own storage) | Does not collect data on the volume (see the note below) | Not tried | — |

**Note on placing a LucidLink filespace on an access point:** A LucidLink filespace is a shared drive that mounts on the desktop. Its data is stored in object storage in LucidLink's own layout, split into blocks and encrypted. LucidLink's documentation says that data is read and written only through the LucidLink client and cannot be placed in or read directly from the bucket (U25, U27). So even if an FSx for ONTAP access point could serve as the S3-style store, the volume would hold LucidLink's blocks, not the original files. NFS and SMB users could not read them as files. I did not check whether LucidLink accepts an access point as its store. To collect data on FSx for ONTAP and share it with NFS and SMB users, LucidLink Connect, which links files in their original form, is the fit.

**How this relates to copying to a bucket:** With server-side copy (U8), the data does not pass through the client that requests the copy. A caller is still needed, and the FSx for ONTAP User Guide procedure uses the AWS CLI (U16). Where a copy in a bucket is needed (bucket-side features, exporting to another team's bucket), use server-side copy or AWS DataSync (U18). In the Mycom case on the AWS blog, the second copy kept in a bucket for analytics was dropped, and analytics now read the volume directly (U17).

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
| Present it as a file path with Mountpoint for Amazon S3 or rclone mount | Use from Linux compute set up for S3 (Mountpoint) or from clients that NFS and SMB cannot reach (rclone mount). For apps that use file paths, consider the NFS or SMB mount above first | Overwrite, append, and delete are off by default. Rename is not supported on general purpose buckets (S3 Express One Zone only; Mountpoint SEMANTICS.md). Even without overwrite enabled, an upload by another client after the existence check can be replaced | Confirmed (2026-11-24, [record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md)) |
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

All sources were read on 2026-11-25 (Japan time), except U16 to U28, whose dates are in each row.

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
| Record | This repository's 2026-11-24 real-environment check | [2026-11-24-client-tools-stage3.en.md](../benchmarks/records/2026-11-24-client-tools-stage3.en.md) |
| tool-facts | This repository's tool fact check | [tool-facts.en.md](tool-facts.en.md) |

## Premises for reading

- A system that is not in the table is not necessarily unsupported.
- The Snowflake and Databricks setups come from the author's validation posts on one environment each. This table does not cover whether each vendor's own documentation lists an FSx for ONTAP access point as a supported configuration.
- The sources list only documents that were opened and read.
