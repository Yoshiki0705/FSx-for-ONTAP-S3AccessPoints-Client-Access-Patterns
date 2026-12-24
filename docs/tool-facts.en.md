# Tool fact check

🌐 **Language**: [日本語](tool-facts.md) | **English**

> **Check date and confirmation level**: I read the official documents on 2026-11-24 (Japan time). The re-checks of the latest versions are dated 2026-12-04 and 2026-12-24. `D` in a table means I opened the official documentation or the official repository document and read that range. `C` means unconfirmed: the documents are silent and I have not confirmed it on a real file system either. The items I checked on a real file system are in the records ([2026-11-24](../benchmarks/records/2026-11-24-client-tools-stage3.en.md), [2026-11-27](../benchmarks/records/2026-11-27-client-tools-additional.en.md)) and in the records linked from each row.

This page puts what the official documents say about four tools (AWS CLI, s5cmd, rclone, Mountpoint for Amazon S3) next to what I measured on a real file system: the latest version, the S3 APIs they use, and how to point them at S3 Access Points. The S3 operations that S3 Access Points support, and their limits, are in the [compatibility matrix cross-check](compatibility-matrix.en.md#s3-operations-used-by-the-tools-and-the-compatibility-list) and in the Playbook constraints note. They are not copied here.

What I measured on a real file system is one run of each operation on one configuration: Region ap-northeast-1, a first-generation `SINGLE_AZ_1` file system (throughput capacity 128 MBps), a UNIX security style volume, and an Amazon Linux 2023 EC2 client. I did not measure NTFS volumes, second-generation file systems, or other Regions (reason: out of scope). Only the 2026-12-24 check ran without connecting to AWS, on my Mac.

## Scope of the check

- The four tools are the ones I ran on a real file system (AWS CLI, s5cmd, rclone, Mountpoint for Amazon S3). For AWS Transfer Family I checked the facts in the documents and then ran SFTP operations on a real file system on 2026-12-05 ([record](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)). I measured File Mover Express 1.2.0 on a real file system on 2026-12-06 ([record](../benchmarks/records/2026-12-06-client-tools-aggregation.en.md)). I did not run the two LucidLink products; I checked only the facts that go into the manual checklists (reason: budget; trying them needs a contract with LucidLink).
- Search-result snippets are not used as sources. Every URL in the tables is a page I opened and read.
- A version is what the official repository shows as the latest on the check date. The versions used in the real-environment checks were recorded with `--version` at run time.

## Latest versions and how to specify access points

The latest versions on 2026-12-24 are AWS CLI 2.44.8, rclone v1.76.1 and Mountpoint v1.26.0; s5cmd is still v2.3.0. The version column of the next table is the latest version on 2026-12-04, not on 2026-12-24. The versions I measured are below the table.

| Tool | Latest version on 2026-12-04 | Entry point for ordinary S3 operations | How to specify S3 Access Points | Sources |
|---|---|---|---|---|
| AWS CLI v2 | 2.43.2 (GitHub tag, commit date 2026-12-02 UTC; 2.42.2 at the 2026-11-24 check). | `aws s3` (`cp`, `sync`, `ls`, `rm`) and `aws s3api` | The ARN and alias formats are in the AWS documentation (`D`, S2). The alias of an FSx for ONTAP access point has the form `<name>-<metadata>-ext-s3alias`. With `aws s3`, an ARN in the form `s3://arn:aws:s3:<region>:<account>:accesspoint/<name>/<key>` and an alias written in the bucket-name position both worked (2026-11-24, once each; [record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md)) | S2, S6, S8 |
| s5cmd | v2.3.0 (released 2024-12-16, the latest GitHub shows) | `s5cmd cp`, `ls`, `sync`, `rm` | The README does not mention access points (`C`). Without `--endpoint-url`, an alias written in the bucket-name position was accepted (2026-11-24, once; [record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md)). Do not add `--endpoint-url` (note 1 below) | S2, S9, S10 |
| rclone | v1.76.0 (2026-11-06) | `rclone copy`, `ls`, `sync`, `mount` | The documents are silent (`C`). With `provider = AWS`, rclone uses virtual-hosted style whatever `force_path_style` is (`D`, S11; the same on a real access point; note 2 below) | S2, S11, S12 |
| Mountpoint for Amazon S3 | 1.25.0 (2026-11-12) | `mount-s3 <bucket or access point> <mount point>` | Access points of S3 general purpose buckets can be given by ARN or alias, and access points of directory buckets by access point name (`D`). An FSx for ONTAP access point mounted by alias and by ARN (2026-11-24, once each) | S13, S15, S16 |

Details moved out of the table cells.

1. s5cmd: the README says a custom `--endpoint-url` falls back to path-style (`D`), and S3 Access Points accept only virtual-hosted-style requests (`D`, S2), so do not add `--endpoint-url`. On 2026-12-24, I confirmed from the headers of requests sent to an S3 endpoint I started locally, without connecting to AWS, that s5cmd sends path-style requests when `--endpoint-url` is given (the responses are not access point responses; [record](../benchmarks/records/2026-12-24-client-request-check.en.md)). I measured only the case through a gateway endpoint without `--endpoint-url`. I did not measure whether s5cmd works with an interface endpoint that has private DNS disabled (reason: out of scope).
2. rclone: the default of `force_path_style` is `true`, but with `provider = AWS` rclone uses virtual-hosted style (the rclone 1.76.0 source agrees). Even with `true` written explicitly, `lsf`, `copyto`, `sync`, `check --size-only`, `lsl`, `moveto` and `delete` succeeded ([2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.en.md#behavior-with-force_path_style--true), [2026-12-06](../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md#other-rclone-operations-with-force_path_style--true), once each). On a real access point, the Host header was virtual-hosted style with both `true` and `false`. On 2026-12-24, I also confirmed from the headers of requests sent to a local S3 endpoint that with `provider = AWS` the style does not change with the value (the responses are not access point responses; [record](../benchmarks/records/2026-12-24-client-request-check.en.md)).

The versions I measured against a real access point are, per tool:

- AWS CLI: 2.38.0 (bundled with the AMI; 2026-11-24) and 2.43.2 (2026-12-05; part of the operations only; [record](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)).
- s5cmd: 2.3.0.
- rclone: 1.76.0.
- Mountpoint: 1.24.0 (2026-11-24) and 1.25.0 (2026-12-06). On 1.25.0 I ran 20 items (10 with the default flags, 10 with `--allow-overwrite --allow-delete`) against both a bucket mount and an access point mount, and all 20 had the same result in both ([record](../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md#mountpoint-1250)). Comparing 1.25.0 with 1.24.0 on the 42 measurement commands whose names start with `mp-` (the 1.24.0 side is in the [exit-code table](../benchmarks/records/20261124-1500/probes.tsv)), the exit codes were the same in all 42 (the addendum of the same record).

The 2026-12-24 request check ran without connecting to AWS, with rclone 1.76.1, AWS CLI 2.38.3 (newer than 2.38.0 and older than 2.43.2) and s5cmd v2.3.0 ([record](../benchmarks/records/2026-12-24-client-request-check.en.md)).

I re-checked the latest versions on 2026-12-04. The AWS CLI moved from 2.42.2 to 2.43.2. Its [changelog](https://github.com/aws/aws-cli/blob/v2/CHANGELOG.rst) for that range has no entry for the `aws s3` commands or s3transfer; the only S3 entry is the new `GetPart` API (2.42.6), which is not among the operations measured here. As of 2026-12-04, the latest versions of s5cmd, rclone and Mountpoint were unchanged since 2026-11-24.

On 2026-12-24 I opened the official release pages (S8, S10, S15, S21) and checked for newer versions. AWS CLI 2.44.8 (the GitHub tag is dated 2026-12-23), rclone v1.76.1 (2026-12-09) and Mountpoint v1.26.0 (2026-12-10) have been released. s5cmd is still at v2.3.0 (2024-12-16) as its latest. I did not measure AWS CLI 2.44.8, rclone 1.76.1 or Mountpoint 1.26.0 on a real access point (reason: out of scope; the real-hardware measurements in this document use versions up to 2026-12-06). The tables in this document show the results for the versions I measured, not the behavior of these newer versions.

## What is confirmed about the S3 APIs each tool uses

For each tool, what the documents confirm and what I measured on a real file system are listed separately. `D` marks an item confirmed in the documents, and `C` an item I have not confirmed. What I measured is one result per item, with the version and conditions written in the record. The 2026-12-24 check, which did not connect to AWS, shows only the requests the clients send and does not show access point responses.

### AWS CLI

Confirmed in the documents:

- An S3-to-S3 copy honors `--copy-props`, and a multipart copy may by default make extra `HeadObject`, `GetObjectTagging` and `PutObjectTagging` calls (`D`, S6).
- `--copy-props none` avoids the extra calls (`D`, S6).
- When `preferred_transfer_client` is `auto`, an S3-to-S3 copy does not use the CRT transfer client (`D`, S7). The conditions under which other transfers resolve to `crt` can change between AWS CLI versions (`D`, S7).
- The default of `multipart_threshold` is 8MB, and the CLI switches to multipart when the file reaches the threshold (`D`, S7).

Measured on a real access point:

- In a 256 MiB copy, `aws s3 cp` issued `UploadPartCopy` 32 times rather than `CopyObject`, and `aws s3api copy-object` issued `CopyObject` ([2026-11-24 record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md#server-side-copy-results), once each).
- With `--copy-props none`, the `GetObjectTagging` call disappeared and `HeadObject` remained (same record).
- `aws s3 cp --no-overwrite` from a local file to an access point sent `If-None-Match: *` and failed with `NotImplemented` with both 2.38.0 and 2.43.2 (once each). The 2.43.2 file was 1 MiB and sent as a PutObject. I did not record the size of the 2.38.0 file.
- For a 64 MiB upload, 2.38.0 was recorded as sending 8 parts (the transfer client was not recorded). In 2.43.2 the transfer client resolved to `crt`, so the number of parts cannot be read. Whether this difference comes from the version is not settled by the records (addendum to the [2026-12-05 record](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)).

A check that did not connect to AWS (AWS CLI 2.38.3 on my Mac, once each; [record](../benchmarks/records/2026-12-24-client-request-check.en.md)):

- In a 20 MiB upload, the `If-None-Match: *` of `--no-overwrite` went on CompleteMultipartUpload alone, after all the parts had been sent. I did not record the transfer client. I did not measure whether a real access point rejects that Complete, or whether an incomplete upload remains when it does (reason: out of scope).
- With no transfer client specified, up to exactly 8 MiB (8,388,608 bytes) was a single PutObject and 9 MiB (9,437,184 bytes) was multipart. The documentation says multipart starts when the file reaches the threshold, so the observation and the documentation do not read the boundary in the same direction. I did not measure whether the version or the transfer client changes this (reason: out of scope). <!-- spoke-checked: size-boundary -->
- `aws s3 cp` does not accept `--storage-class FSX_ONTAP` and fails in CLI validation before sending a request. `aws s3api` accepts it.

### s5cmd

Confirmed in the documents:

- An S3-to-S3 copy runs on the server side (`D`, S9).
- The README says copying objects larger than "5GB" is not supported (`D`, S9; the limit I measured is 5 GiB = 5,368,709,120 bytes).
- With a wildcard, it sends a listing request for the prefix up to the first wildcard (`D`, S9).
- `--use-list-objects-v1` switches to the V1 listing API (`D`, S9). The README does not say which version is the default.

Measured on a real access point:

- The log of the 256 MiB copy shows no API names.
- For the 6 GiB copy, CloudTrail showed one `CopyObject`, and it failed with `InvalidRequest`. The 5 GiB boundary is also in the Playbook (FSx-for-ONTAP-Adoption-Playbook) [constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) ([2026-11-30 record](../benchmarks/records/2026-11-30-client-tools-followup.en.md#s5cmd-copy-from-a-bucket-to-an-access-point-6-gib)).
- A repeated `cp -n` (`--no-clobber` in the README) from local to the access point skipped the existing keys, with exit code 0, 0 transfers and 0 errors ([2026-12-06 record](../benchmarks/records/2026-12-06-client-tools-aggregation.en.md), once). The README example is a download from S3 to local that errors when the file exists, which is the other direction. I did not read which API it used to check existence against an access point.

A check that did not connect to AWS:

- Against a mock endpoint, `cp -n` issued `HeadObject` before PutObject and sent no PUT when the key existed ([2026-12-24 record](../benchmarks/records/2026-12-24-client-request-check.en.md); not a result from an access point).

### rclone

Confirmed in the documents:

- A copy within one remote is a server-side copy (`D`, S11).
- Objects above `--s3-copy-cutoff` (default 4.656 GiB, maximum 5 GiB) are copied in chunks of that size (`D`, S11).
- The modification time is kept in `X-Amz-Meta-Mtime`, and reading it needs an extra `HEAD` (`D`, S11).
- Multipart or encrypted objects use `X-Amz-Meta-Md5chksum` (`D`, S11).
- The AWS documentation says the ETag is not an MD5 digest and that checksum values are not stored in the volume or returned in responses (`D`, S1).
- The rclone documentation says `check` compares by MD5 or SHA1 hash (`D`, S20). To compare sizes only, use `--size-only`. To fetch the data from both sides and compare it, use `--download` (`D`, S20; the page says it can be used for remotes that do not support hashes).

Measured on a real access point:

- The rclone settings I measured with are `provider = AWS`, `env_auth = true`, `force_path_style = false` and `no_check_bucket = true` (environment section of the [2026-11-24 record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md)). I did not measure a configuration without `no_check_bucket` against an access point (reason: out of scope).
- I have not confirmed which listing API version it uses (`C`).
- The server-side copy was `CopyObject` for 256 MiB and a two-part multipart copy (`UploadPartCopy`) for 6 GiB. The 5 GiB boundary is also in the Playbook (FSx-for-ONTAP-Adoption-Playbook) [constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) ([2026-11-24](../benchmarks/records/2026-11-24-client-tools-stage3.en.md#server-side-copy-results), [2026-12-06](../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md#6-gib-server-side-copies-between-the-volume-and-a-bucket)).
- In a server-side copy, it sends the source's storage class on the request for the destination. The failed `CopyObject` of the default command on 2026-11-24 carried `X-Amz-Storage-Class: STANDARD` ([server-side copy](server-side-copy.en.md)).
- `rclone check` cannot compare hashes on an access point by default, and `0 differences` does not show that the contents match ([record](../benchmarks/records/2026-11-30-client-tools-followup.en.md#rclone-check-result)). I did not measure `--download` on an access point (reason: out of scope).
- The original modification time of files put in with `rclone sync` stays in the S3 metadata `mtime`, and the modification time seen from NFS is the upload time ([2026-12-06 record](../benchmarks/records/2026-12-06-client-tools-aggregation.en.md)).

A check that did not connect to AWS:

- Against a mock endpoint, I saw `--download` issue a `GET` and compare the body. In a server-side copy, it put the storage class returned by the source's `HEAD` on the request for the destination, unchanged ([record](../benchmarks/records/2026-12-24-client-request-check.en.md)).
- Without `--s3-no-check-bucket`, a bucket-creating `PUT /bkt` was sent before the upload (same record).

### Mountpoint for Amazon S3

Confirmed in the documents:

- Writing creates new files by default. Overwrite works only with `--allow-overwrite` and when the existing file is opened truncated. Delete needs `--allow-delete` (`D`, S14).
- Rename and append apply only to S3 Express One Zone (directory buckets in an Availability Zone), and append also needs `--incremental-upload` (`D`, S14).
- Creating a directory is a local-only operation (`D`, S14).

Measured on a real access point:

- Against an FSx for ONTAP access point, the 1.24.0 debug log showed `ListObjectsV2`, `HeadObject`, `GetObject`, `PutObject`, `CreateMultipartUpload`, `UploadPart`, `CompleteMultipartUpload` and `DeleteObject` ([2026-11-24 record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md#results-per-tool)). The purpose of the 1.24.0 `PutObject` cannot be read from the records.
- In 1.25.0, the one `PutObject` was the rename request (HTTP 501), and the 1 MiB new-file write was sent with the three multipart APIs ([addendum to the record](../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md)).
- `mkdir` failed with `File exists` when a key prefix of the same name already existed (on a 1.25.0 mount with `--allow-overwrite --allow-delete`, and the same for a bucket; [addendum to the record](../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md)). The cause was that a mount with the default flags had just written under the same prefix, not a version difference. The same step on 1.24.0 also gave exit code 1, but no log shows its message.
- The Playbook (FSx-for-ONTAP-Adoption-Playbook) [evidence locator](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/reference/verification-evidence-locator.md) (Japanese) covers the 5 GiB and 50 GiB boundaries and does not cover which APIs Mountpoint issues. <!-- spoke-checked: size-boundary -->

## Facts confirmed for the other tools

| Tool | Confirmed fact | Source |
|---|---|---|
| AWS Transfer Family | FSx for ONTAP is used through S3 Access Points. The prerequisites are ONTAP 9.17.1 or later, and the file system and the access point in the same Region and the same account. Only aliases work; ARNs and virtual-hosted-style URIs do not. Rename and append are unsupported. Requests from Transfer Family are denied when the access point has a VPC network origin. IAM policy resources use the ARN, not the alias. I ran the SFTP operations on a real file system on 2026-12-05 ([record](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)) | S17 |
| File Mover Express | An open-source tool published by AWS (awslabs). I measured 1.2.0 on 2026-12-06. The download succeeded, and the upload failed with `InvalidStorageClass` whatever storage class the configuration held ([record](../benchmarks/records/2026-12-06-client-tools-aggregation.en.md)). The configuration holds a bucket name, a Region and a profile, and the network section has a field for an "S3 Access Point/VPC Endpoint" address | S18 |
| LucidLink Connect | A data store holds a bucket name, access key, secret key, Region, endpoint, and a virtual-hosted-style flag. The documents say only `GetObject` permission is needed. Whether an FSx for ONTAP access point alias can be given is not stated | S19 |

## What the documents do not settle

These two points cannot be decided from the documents alone. That s5cmd and rclone accept the alias, and that Mountpoint mounts by alias and by ARN, I confirmed on a real file system on 2026-11-24 ([record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md)). Which API each tool issues in a server-side copy is in [server-side copy](server-side-copy.en.md).

1. Whether the Mountpoint README covers FSx for ONTAP access points. The README says it does not support S3-compatible storage other than Amazon S3 (S16). An FSx for ONTAP access point is an AWS S3 endpoint, but it cannot be read from the README whether that README covers it.
2. Whether the two LucidLink products (Connect and the filespace) accept an FSx for ONTAP access point alias. The official documents are silent, and I have not run them either (reason: budget; trying them needs a contract with LucidLink). This stays in the checklist that the user fills in by hand.

## List of sources

The check date is based on 2026-11-24 (Japan time). The re-checks of the latest versions are dated 2026-12-04 and 2026-12-24. On 2026-12-24 I opened and read S1, S8, S10, S15, S20 and S21. The date on which I read S17 to S19, added after 2026-11-24, is not recorded in this document. S5 is cited by [server-side copy](server-side-copy.en.md).

| ID | Source | URL |
|---|---|---|
| S1 | FSx for ONTAP User Guide: Access point compatibility | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html |
| S2 | FSx for ONTAP User Guide: Referencing access points | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/referencing-access-points-for-fsxn.html |
| S3 | FSx for ONTAP User Guide: Configuring network access | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/configuring-network-access-for-s3-access-points.html |
| S4 | FSx for ONTAP User Guide: Managing access point access | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/s3-ap-manage-access-fsxn.html |
| S5 | What's New (2026-11, server-side copy with S3 Access Points) | https://aws.amazon.com/about-aws/whats-new/2026/11/s3-access-points-server-side-copy-fsx/ |
| S6 | AWS CLI reference: `aws s3 cp` | https://docs.aws.amazon.com/cli/latest/reference/s3/cp.html |
| S7 | AWS CLI S3 configuration | https://docs.aws.amazon.com/cli/latest/topic/s3-config.html |
| S8 | AWS CLI tags (GitHub) | https://github.com/aws/aws-cli/tags |
| S9 | s5cmd README | https://github.com/peak/s5cmd/blob/master/README.md |
| S10 | s5cmd releases | https://github.com/peak/s5cmd/releases |
| S11 | rclone S3 documentation | https://rclone.org/s3/ |
| S12 | rclone releases | https://github.com/rclone/rclone/releases |
| S13 | Mountpoint configuration (CONFIGURATION.md) | https://github.com/awslabs/mountpoint-s3/blob/main/doc/CONFIGURATION.md |
| S14 | Mountpoint file behavior (SEMANTICS.md) | https://github.com/awslabs/mountpoint-s3/blob/main/doc/SEMANTICS.md |
| S15 | Mountpoint changelog | https://github.com/awslabs/mountpoint-s3/blob/main/mountpoint-s3/CHANGELOG.md |
| S16 | Mountpoint README | https://github.com/awslabs/mountpoint-s3/blob/main/README.md |
| S17 | Transfer Family User Guide: FSx for NetApp ONTAP | https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html |
| S18 | File Mover Express: Configuration | https://awslabs.github.io/filemoverexpress/docs/Configuration |
| S19 | LucidLink Connect Overview | https://developer.lucidlink.com/docs/connect/overview |
| S20 | rclone command: `rclone check` | https://rclone.org/commands/rclone_check/ |
| S21 | rclone changelog | https://rclone.org/changelog/ |
