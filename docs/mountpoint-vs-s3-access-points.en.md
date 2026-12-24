# Mountpoint for Amazon S3 and S3 Access Points: choosing between them

🌐 **Language**: [日本語](mountpoint-vs-s3-access-points.md) | **English**

> **Level**: The tables combine what the official documents said when I read them on 2026-11-24 with the results I measured on a real file system (each with a date and a link to the record). Source IDs are in the source list of the [tool fact check](tool-facts.en.md). All the results measured on a real file system are in the last section. They are one run of each operation on a first-generation `SINGLE_AZ_1` file system in ap-northeast-1 (UNIX security style volume, Amazon Linux 2023 EC2 client). `C` means unconfirmed: the documents are silent and I have not confirmed it on a real file system either.

There are three ways to reach FSx for ONTAP data. This page lines up the constraints of the three paths on the same axes and gives pointers for choosing. Each path suits some situations and not others, and nothing here ranks them.

## The three paths compared

| Mark | Path | Entry point | Prerequisite on FSx for ONTAP |
|---|---|---|---|
| a | Mount an access point with Mountpoint for Amazon S3 | `mount-s3 <alias> <mount point>`. `rclone mount` serves the same purpose (the difference in behavior is in the [record](../benchmarks/records/2026-12-06-client-tools-aggregation.en.md)) | The documents do not say whether Mountpoint accepts an FSx for ONTAP access point. On 2026-11-24 (1.24.0) and 2026-12-06 (1.25.0), the mount and basic operations worked, checked once each ([section below](#is-there-a-basis-for-using-mountpoint-on-fsx-for-ontap-data)) |
| b | Reach the access point with a tool that uses the S3 API directly (AWS CLI, s5cmd, rclone) | `aws s3 ...`, `s5cmd ...`, `rclone ...` | An ARN or alias can be given. For AWS CLI this is documented (S6); for s5cmd and rclone the documents are silent, and both accepted the alias in the 2026-11-24 measurement (once each) |
| c | Mount the FSx for ONTAP volume directly over NFS or SMB (for reference) | The OS `mount` | Attaching an access point does not change behavior over NFS and SMB (S4) |

## Constraints per axis

| Axis | a: Mountpoint | b: S3 API tools | c: NFS or SMB (reference) | Sources |
|---|---|---|---|---|
| Renaming a file | Does not emulate rename on S3 general purpose buckets. Rename applies only to S3 Express One Zone. It failed with `Function not implemented` on both a general purpose bucket and an FSx for ONTAP access point (1.24.0 and 1.25.0). In the 1.25.0 log, Mountpoint sent a rename request to S3, and both returned HTTP 501 `NotImplemented` (a service response, not a client-side refusal) | The compatibility list for FSx for ONTAP access points has no operation that corresponds to rename (it is a partial list). The Transfer Family documentation says rename and append are unavailable | Renamed over NFS, and the new name was listed through the S3 API (2026-11-27, once; [record](../benchmarks/records/2026-11-27-client-tools-additional.en.md)) | S14, S17 |
| Append | Only S3 Express One Zone directory buckets. Needs `--incremental-upload`. It failed with `Operation not permitted` on both a general purpose bucket and an FSx for ONTAP access point (the same with `--allow-overwrite --allow-delete`; `--incremental-upload` was not set) | `PutObject` rewrites the whole object (general S3 API behavior, `C`) | Appended over NFS, and the content and size after the append were read through the S3 API (2026-11-27, once) | S14, S17 |
| Overwrite | By default only creates new files. However, if another client creates the same key after the existence check, the write can replace it when it completes (S14; enabling the cache widens this window). I did not measure how this race plays out on an FSx for ONTAP access point (reason: out of scope; the AWS documentation says conditional writes are not supported). Overwrite needs `--allow-overwrite` and a write that truncates. With `--allow-overwrite --allow-delete`, overwrite and delete succeeded (1.24.0 and 1.25.0) | `PutObject` can write the same key. Conditional writes are unsupported | A file system operation that can be run (`C`) | S1, S14 |
| Directories | Inferred from `/` in keys. `mkdir` is a local-only operation. It failed with `File exists` when a key prefix of the same name already existed (once, on a 1.25.0 mount with `--allow-overwrite --allow-delete`, and the same for a bucket; [record](../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md)). An existing directory can be neither removed nor renamed | Listed as key prefixes. Writing a key with a prefix through the S3 API created directories of the same name (mode 777) over NFS (2026-11-27, once each) | Real directories can be created and removed (`C`) | S14 |
| Metadata | Does not emulate changing ownership or permissions. Modification time and size are limited and cannot be changed | Object metadata. The owner and mode seen over NFS followed the file system user of the access point that wrote the file ([record](../benchmarks/records/2026-11-27-client-tools-additional.en.md)). I have not confirmed whether they show up as S3 metadata | Files carry an owner, permissions, and ACLs | S4, S14 |
| Where permissions are decided | S3 decides with the process's IAM credentials, then the permissions of the file system user set on the access point decide. Locally, by default only the user who mounted can read (`--allow-other` widens this) | Decided by IAM and the access point policy, then by the permissions of the file system user | The client's identity is judged by the volume's security style (UNIX mode bits or NFSv4 ACLs, NTFS ACLs) | S4, S14 |
| Network path | HTTPS to the S3 endpoint. For a VPC-origin access point, go through a VPC endpoint in the same VPC. An interface endpoint needs `--endpoint-url` unless private DNS is enabled (a gateway endpoint is used automatically) | The same. Tools treat `--endpoint-url` differently (s5cmd falls back to path-style) | File protocols directly to the SVM endpoint (`C`: unconfirmed; no source taken on this page) | S3, S9, S13 |
| Cache | Optional metadata and data caching exists. When enabled, the metadata time-to-live defaults to 1 minute. Even without the cache, an object that another client changed or deleted can show stale metadata through `stat` for up to 1 second by default, if Mountpoint had accessed it just before | The tools keep no cache (`C`) | Follows the NFS and SMB client caches (`C`) | S14 |
| Suited to | The use Mountpoint is designed for (reading large S3 objects at high throughput from many clients; writing new files sequentially from one client). I did not measure throughput on an FSx for ONTAP access point (reason: out of scope; no record takes performance numbers) | Bulk copy, sync, batch jobs. Server-side copy ([server-side copy](server-side-copy.en.md)) | Applications that need POSIX operations (rename, append, permission changes) | S14 |

## How to choose

| Condition | Path to consider first | What to confirm |
|---|---|---|
| The application accepts only file paths, and the primary copy of the data is on an FSx for ONTAP volume | c | The design of client identities and ACLs. Network reachability to the volume |
| The application accepts only file paths, and the primary copy of the data is in an S3 general purpose bucket | Mount the bucket with Mountpoint (outside the paths on this page) | To copy data between the two, use [server-side copy](server-side-copy.en.md) |
| Bulk copy, scheduled sync, batch ingest | b | Whether the tool accepts the access point alias, and whether it issues operations that the AWS compatibility list (see the [compatibility matrix](compatibility-matrix.en.md#s3-operations-used-by-the-tools-and-the-compatibility-list)) marks as not supported |
| An application that uses rename, append, or permission changes | c | How the same data will be used from the S3 API side |
| You want to narrow S3-side permissions with IAM and the access point | b | The permissions of the access point's file system user remain the real upper bound |
| Moving data to and from a bucket in another account | b | Same-Region copies only. [Server-side copy](server-side-copy.en.md) |
| Linux compute that reads S3 with an IAM role needs to read data written over NFS or SMB (without NFS exports or Active Directory join) | a | The application must not rename, append to, or edit existing files. The documents do not say whether this is supported, so try the operations you use first |

## Is there a basis for using Mountpoint on FSx for ONTAP data

On 2026-12-06 I searched AWS documentation, AWS blogs, AWS re:Post, and the Mountpoint GitHub issues for a use of Mountpoint with FSx for ONTAP access points. I found no public material that describes this use. Not finding it does not prove that no use exists.

What the sources I read say (viewed on 2026-12-06). I read the README in full. For the blog and the user guide, I fetched the full page text and searched it for the words Mountpoint and mount.

| Source | What it says |
|---|---|
| [Mountpoint README](https://github.com/awslabs/mountpoint-s3/blob/main/README.md) (S16) | Designed for Amazon S3. It names three good fits: reading large S3 objects from many instances, reading part of a large data set without knowing in advance which objects, and writing output to S3 directly. On other storage services with S3-like APIs it may work, but those uses are not supported |
| AWS Storage Blog "[Bridge legacy and modern applications with Amazon S3 Access Points for Amazon FSx](https://aws.amazon.com/blogs/storage/bridge-legacy-and-modern-applications-with-amazon-s3-access-points-for-amazon-fsx/)" (posted 2026-03-05) | Existing file-based applications mount the file system from EC2 over NFS or SMB. Container applications use the access point through the AWS SDK. Mountpoint does not appear | <!-- allow:naming: verbatim page title -->
| FSx for ONTAP User Guide "[Accessing your data via Amazon S3 access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/accessing-data-via-s3-access-points.html)" | Access points let applications and services that work with S3 use file data without moving it. Mountpoint does not appear |

This repository treats it as follows.

- If an application that uses file paths works on data in an FSx for ONTAP volume, mount the volume over NFS or SMB (path c). Mountpoint's write constraints (overwrite, append, rename) do not apply.
- If the primary copy of the data is in an S3 general purpose bucket and the application reads it by file path, mount that bucket with Mountpoint. This is the use the Mountpoint README describes. To copy data between the volume and the bucket, use [server-side copy](server-side-copy.en.md).
- If Linux compute that reads S3 with an IAM role needs to read data written over NFS or SMB, mounting the access point with Mountpoint is an option (the last row of the "How to choose" table). The mount and basic operations worked on 2026-11-24 and 2026-12-06.
- Other client tools' users, their problems, and the form each takes when data is collected on FSx for ONTAP are in the [per-tool results table](tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap).

## Results measured on a real file system

I checked paths a and b once each on a real file system on 2026-11-24 ([2026-11-24 record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md)). Mountpoint 1.24.0 mounted the FSx for ONTAP access point by both alias and ARN. New writes and reads succeeded. With the default flags, overwrite, append and delete failed with `Operation not permitted`, and rename failed with `Function not implemented`. With `--allow-overwrite --allow-delete`, overwrite and delete succeeded, and rename and append failed. Every result was the same as a mount of an ordinary bucket in the same run.

On 2026-12-06 I ran 20 items of the same kind on Mountpoint 1.25.0 (10 with the default flags, 10 with `--allow-overwrite --allow-delete`) against both a bucket mount and an access point mount, and all 20 had the same result in both ([2026-12-06 record](../benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md#mountpoint-1250)). `mkdir` on the mount with `--allow-overwrite --allow-delete` failed with `File exists` on both, because a key prefix of the same name already existed.

`rclone mount` (`--vfs-cache-mode writes`) could run the rename and append that Mountpoint rejects. Renaming a file ran as a server-side copy followed by a delete inside the same access point, and `chmod 600` succeeded but the mode seen over NFS stayed 644. A symbolic link failed without `--links` (2026-12-06, once each; [record](../benchmarks/records/2026-12-06-client-tools-aggregation.en.md)).

Path c was checked on 2026-11-27 with an NFS v4.1 mount: the same files could be read and written over NFS and the S3 API ([2026-11-27 record](../benchmarks/records/2026-11-27-client-tools-additional.en.md)).
