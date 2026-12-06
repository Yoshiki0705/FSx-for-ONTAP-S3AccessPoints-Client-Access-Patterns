# Mountpoint for Amazon S3 and S3 Access Points: choosing between them

🌐 **Language**: [日本語](mountpoint-vs-s3-access-points.md) | **English**

> **Level**: The tables record what the official documents said when I read them on 2026-11-24. Source IDs are in the source list of the [tool fact check](tool-facts.en.md). The result of running it on a real file system is in the last section. `C` means the documents are silent and nothing has been measured.

There are three ways to reach FSx for ONTAP data. This page lines up the constraints of the three paths on the same axes and gives pointers for choosing. Each path suits some situations and not others, and nothing here ranks them.

## The three paths compared

| Mark | Path | Entry point | Prerequisite on FSx for ONTAP |
|---|---|---|---|
| a | Mount an access point with Mountpoint for Amazon S3 | `mount-s3 <alias> <mount point>` | The documents do not say whether Mountpoint accepts an FSx for ONTAP access point. On 2026-11-24 the mount and basic operations worked, checked once ([section below](#is-there-a-basis-for-using-mountpoint-on-fsx-for-ontap-data)) |
| b | Reach the access point with a tool that uses the S3 API directly (AWS CLI, s5cmd, rclone) | `aws s3 ...`, `s5cmd ...`, `rclone ...` | An ARN or alias can be given. For AWS CLI this is documented (S6); for s5cmd and rclone the documents are silent (`C`) |
| c | Mount the FSx for ONTAP volume directly over NFS or SMB (for reference) | The OS `mount` | Attaching an access point does not change behavior over NFS and SMB (S4) |

## Constraints per axis

| Axis | a: Mountpoint | b: S3 API tools | c: NFS or SMB (reference) | Sources |
|---|---|---|---|---|
| Renaming a file | Does not emulate rename on S3 general purpose buckets. Rename applies only to S3 Express One Zone | The compatibility list for FSx for ONTAP access points has no operation that corresponds to rename (it is a partial list). The Transfer Family documentation says rename and append are unavailable | A file system operation that can be run (`C`: no source taken on this page) | S14, S17 |
| Append | Only S3 Express One Zone. Needs `--incremental-upload` | `PutObject` rewrites the whole object (general S3 API behavior, `C`) | A file system operation that can be run (`C`) | S14, S17 |
| Overwrite | By default only creates new files. Overwrite needs `--allow-overwrite` and a write that truncates | `PutObject` can write the same key. Conditional writes are unsupported | A file system operation that can be run (`C`) | S1, S14 |
| Directories | Inferred from `/` in keys. `mkdir` is a local-only operation. An existing directory can be neither removed nor renamed | Listed as key prefixes. How they map to real directories in the volume is `C` | Real directories can be created and removed (`C`) | S14 |
| Metadata | Does not emulate changing ownership or permissions. Modification time and size are limited and cannot be changed | Object metadata. Whether a file's UNIX owner and permissions show up as S3 metadata is `C` | Files carry an owner, permissions, and ACLs | S4, S14 |
| Where permissions are decided | S3 decides with the process's IAM credentials, then the permissions of the file system user set on the access point decide. Locally, by default only the user who mounted can read (`--allow-other` widens this) | Decided by IAM and the access point policy, then by the permissions of the file system user | The client's identity is judged by the volume's security style (UNIX mode bits or NFSv4 ACLs, NTFS ACLs) | S4, S14 |
| Network path | HTTPS to the S3 endpoint. For a VPC-origin access point, go through a VPC endpoint in the same VPC. An interface endpoint needs `--endpoint-url` | The same. Tools treat `--endpoint-url` differently (s5cmd falls back to path-style) | File protocols directly to the SVM endpoint (`C`: no source taken on this page) | S3, S9, S13 |
| Cache | Optional metadata and data caching exists. When enabled, the metadata time-to-live defaults to 1 minute. An object changed by another client can show stale metadata for up to 1 second by default | The tools keep no cache (`C`) | Follows the NFS and SMB client caches (`C`) | S14 |
| Suited to | Applications that read large objects at high throughput. Writing new files sequentially from one client | Bulk copy, sync, batch jobs. Server-side copy ([server-side copy](server-side-copy.en.md)) | Applications that need POSIX operations (rename, append, permission changes) | S14 |

## How to choose

| Condition | Path to consider first | What to confirm |
|---|---|---|
| The application accepts only file paths, and the primary copy of the data is on an FSx for ONTAP volume | c | The design of client identities and ACLs. Network reachability to the volume |
| The application accepts only file paths, and the primary copy of the data is in an S3 general purpose bucket | Mount the bucket with Mountpoint (outside the paths on this page) | To copy data between the two, use [server-side copy](server-side-copy.en.md) |
| Bulk copy, scheduled sync, batch ingest | b | Whether the tool accepts the access point alias, and whether it issues operations that the compatibility list marks as not supported |
| An application that uses rename, append, or permission changes | c | How the same data will be used from the S3 API side |
| You want to narrow S3-side permissions with IAM and the access point | b | The permissions of the access point's file system user remain the real upper bound |
| Moving data to and from a bucket in another account | b | Same-Region copies only. [Server-side copy](server-side-copy.en.md) |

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
- If Linux compute set up to read S3 with an IAM role (without NFS exports or Active Directory join) needs data produced on the NAS side, mounting the access point with Mountpoint is an option. The mount and basic operations worked on 2026-11-24, but the documents do not say whether this is supported. Check the operations you use in your own environment first.
- Other client tools' users, their problems, and the form each takes when data is collected on FSx for ONTAP are in the [collecting table in the use cases](use-cases.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap).

## Results of the 2026-11-24 run

Paths a and b were each checked once on a real file system on 2026-11-24 ([2026-11-24 record](../benchmarks/records/2026-11-24-client-tools-stage3.en.md)). Mountpoint for Amazon S3 mounted the FSx for ONTAP access point by both alias and ARN. New writes, reads, overwrite and delete (with the flags), rename and append gave the same results as a mount of an ordinary bucket in the same run. Path c was checked on 2026-11-27 with an NFS v4.1 mount: the same files could be read and written over NFS and the S3 API ([2026-11-27 record](../benchmarks/records/2026-11-27-client-tools-additional.en.md)).
