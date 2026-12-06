# 2026-12-06 Seven follow-up checks on an FSx for ONTAP file system
🌐 **Language**: [日本語](2026-12-06-unmeasured-items-recheck.md) | **English**
> **Class**: Sample run. One configuration, each operation run once; only success or failure, counts, and content hash matches were recorded. No performance numbers were recorded. IDs, the account ID, access point aliases, and IP addresses are redacted.

Earlier records listed seven items as not run, although this file system could run them. I ran each item once. I checked the results over an NFS mount of the same FSx for ONTAP volume.
## Environment
| Item | Entry |
|---|---|
| benchmark_run_id | 20261206-v5 |
| Date | 2026-12-06 19:35–21:51 (JST), from creation to removal |
| Region | ap-northeast-1 |
| FSx for ONTAP configuration | The existing test file system (first generation `SINGLE_AZ_1`, throughput capacity 128 MBps, SSD 1,024 GiB). I created a 40 GiB UNIX security style volume for this check only and deleted it at teardown |
| ONTAP version | Not read this time (the ONTAP REST API was not called) |
| S3 Access Points settings | Three on the same volume: file system user UNIX `root` with VPC network origin, UNIX `pcuser` (UID 65534) with VPC origin, and `root` with internet origin. No access point policy, except for the check in the section on the `aws:SourceVpc` deny |
| Client | EC2 t3.large, Amazon Linux 2023, in the same subnet as the file system. The same volume was mounted over NFS v4.1 to check results |
| Tools and versions | AWS CLI 2.38.0 (bundled with the AMI), s5cmd 2.3.0, rclone 1.76.0, Mountpoint for Amazon S3 1.25.0 (the AMI repository build `1.25.0+1.amzn2023`), OpenSSH `sftp` |
| Repetitions and aggregation | Each operation once; no aggregation |
| Measurement class | Sample run |
| Cleanup | Deleted the volume, the three access points, the EC2 instance, two IAM roles and the instance profile, the Transfer Family server and user, the security group, and the comparison bucket, and read each back. See "Cleanup result" |
## Overwriting in a directory with the sticky bit
This uses the same setup as the [overwrite and permissions record](2026-12-06-overwrite-permission-pcuser.en.md). I created three directories: `plain` (mode 777) with a `root`-owned file, `sticky` (mode 1777) with a `root`-owned file, and `stickyown` (mode 1777) with a file owned by UID 65534. All files have mode 644.

| Operation (`put-object` through the `pcuser` access point) | Result |
|---|---|
| Overwrite `plain/f.txt` (`root`-owned) | Succeeded. The inode changed and the owner became 65534:65534 |
| Overwrite `sticky/f.txt` (`root`-owned) | `AccessDenied`. The file was unchanged |
| Overwrite `stickyown/f.txt` (owned by UID 65534) | Succeeded |
| Create `sticky/new.txt` | Succeeded |
| Control: overwrite `sticky/f.txt` through the `root` access point | Succeeded |

Even with mode 777 on the directory, `pcuser` could not overwrite a file it did not own once the sticky bit was set. The sticky bit restricts deleting and renaming other users' files in a directory. This matches an overwrite that replaces the file. I did not read ONTAP's internal implementation.
## The `aws:SourceVpc` deny on an internet-origin access point
I attached to an internet-origin access point a policy of the same shape as the AWS user guide example ([Configuring network access for Amazon S3 access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/configuring-network-access-for-s3-access-points.html)). It has an Allow (`StringEquals aws:SourceVpc`) for the `root` role inside the VPC and a Deny (`StringNotEquals aws:SourceVpc`) for everyone. The VPC has an S3 gateway endpoint.

| Operation | Result |
|---|---|
| Before the policy, `put-object` from a Mac outside the VPC | Succeeded |
| After the policy, `put-object` and list from the Mac outside the VPC | Both `AccessDenied` (the message says the calling IAM role is not authorized for `s3:PutObject` and `s3:ListBucket`) |
| After the policy, `put-object`, list, and get from the EC2 instance inside the VPC | All succeeded |
| After the policy, a 1 MiB and a 5.5 GiB upload from AWS Transfer Family SFTP | Both `Permission denied`. They succeeded once the policy was removed (next section) |

Requests from Transfer Family come from outside the VPC, so they hit the `aws:SourceVpc` deny. An access point used by a service outside the VPC cannot carry this deny.
## An upload over 5 GiB with AWS Transfer Family
I put the endpoint in the VPC (connected from the same VPC as the EC2 instance), created a service-managed user, and mapped its home directory to a directory under the internet-origin access point. The server name did not resolve inside the VPC, so I connected to the endpoint's private IP.

| Operation | Result |
|---|---|
| `put` 1 MiB with `sftp` | Succeeded |
| `put` 5,905,580,032 bytes (5.5 GiB) with `sftp` | Succeeded in 130 seconds. A file of the same size appeared over NFS and its SHA-256 matched the source |

The upload limit for an access point is 50 GiB per object. I checked an upload over 5 GiB once, at 5.5 GiB.
## 6 GiB server-side copies between the volume and a bucket
I created a 6,442,450,944-byte (6 GiB) random file in a general purpose bucket and recorded its SHA-256.

| Direction and tool | Result |
|---|---|
| Bucket to access point, `rclone copyto` (`--s3-storage-class FSX_ONTAP`) | Succeeded in 21 seconds. The log says a multipart copy with 2 parts, with 2 requests that carry `partNumber` and `uploadId`. The SHA-256 matched over NFS |
| Access point to bucket, `aws s3 cp` (control) | Succeeded in 19 seconds. SHA-256 matched |
| Access point to bucket, `aws s3api copy-object` | Failed with `InvalidRequest` (the copy source is larger than the maximum allowed) |
| Access point to bucket, `s5cmd cp` | Failed with `InvalidRequest` (copy source limit 5,368,709,120 bytes) |
| Access point to bucket, `rclone copyto` (`--s3-storage-class STANDARD`) | Succeeded. SHA-256 matched |

rclone switches to a multipart copy when the source is larger than 5 GiB (the source is larger than `--s3-copy-cutoff`), and so does `aws s3 cp`. `aws s3api copy-object` and `s5cmd`, which use a single `CopyObject`, fail on a source over 5 GiB.
## Other rclone operations with `force_path_style = true`
I ran the same operations once with `force_path_style = false` and once with `true` (one 64 MiB file and 20 small files).

| Operation | `false` | `true` |
|---|---|---|
| `lsf`, `copyto` (upload and download), `sync` (first), `sync` (second, no change), `check --size-only`, `lsl`, `moveto`, `delete` | All succeeded | All succeeded |
| Downloaded file | Matched | Matched |
| Files transferred by the second `sync` | 0 | 0 |
| `Host` header of the request | `<alias>.s3.ap-northeast-1.amazonaws.com` | The same (virtual-hosted style) |

With `true` too, requests were sent in virtual-hosted style. `moveto` runs as a server-side copy inside the same access point followed by a delete.
## Mountpoint 1.25.0
I ran the same cases as in the [2026-11-24 record](2026-11-24-client-tools-stage3.en.md) with 1.25.0. For the bucket mount (control) and the access point mount, the success or failure of 20 probes (10 with default flags and 10 with `--allow-overwrite --allow-delete`) matched.

| Item | Result (same for the bucket and the access point) |
|---|---|
| Mount, list, write a new file, read, write in a directory | Succeeded |
| Overwrite, rename, append, delete with default flags | Failed |
| Overwrite and delete with `--allow-overwrite --allow-delete` | Succeeded |
| Rename and append with the same flags | Failed |
| `mkdir` on the mount with the same flags | Failed (the same for the bucket; I did not check why) |
| Mount and list by access point ARN | Succeeded |

## When the space of incomplete parts returns
The 2026-11-30 record found that the space used by the parts of an incomplete multipart upload did not show in the volume's used space but did show in the aggregate. When the space returns after an abort could not be measured, because other writes were mixed in. This time I re-measured it, reading the ONTAP REST aggregate used space (`space.block_storage.used`) every 20 to 30 seconds. I got the password from Secrets Manager with a read permission that I attached to the EC2 role temporarily (one authentication check, HTTP 200).

The procedure: read the used space for 4 minutes as a baseline, start a multipart upload, upload 20 parts of 100 MiB (2,000 MiB), wait 3 minutes, abort, and keep reading for 23 minutes.

| Point in time | Difference in used space from the baseline |
|---|---|
| Before sending parts (baseline) | 0 |
| Right after the 20 parts were sent | About +770 MiB |
| Just before the abort (3 minutes later) | +758 MiB |
| 23 minutes after the abort (just before 12:42 UTC) | +1,048 MiB |

- In the first minute of the baseline, the used space was 88 GiB above the value just before sending, and over the next 3 minutes the difference shrank to the order of 100 MiB. Other writes or deletes were continuing on the same file system.
- The space used by the parts rose while they were sent. It was about 770 MiB, smaller than the about 1,984 MiB in the 2026-11-30 record. This time I sent the same 100 MiB part 20 times. I did not check the cause of the difference.
- After the abort, the used space did not decrease for 23 minutes. It kept the same slope of about +10 MiB per minute.
- 23 minutes after the abort (12:42 UTC), the used space dropped by 64 GiB and then by 40 GiB. I cannot tell this apart from another delete, so I cannot read it as the time the parts' space returned.

I still do not know when the space returns. I did not measure beyond 23 minutes (reason: technically hard, because on a shared file system other writes and deletes move the aggregate used space by more than 60 GiB in a minute). I did not read the volume's `space.used` this time.
## Cleanup result
I read back the volume, the three access points, the two IAM roles (EC2 and Transfer Family) and the instance profile, the Transfer Family server and user, the security group, and the comparison bucket as gone, with describe and head calls. The EC2 instance showed `terminated`, and the tag search still listed it. I deleted the Transfer Family server right after the checks (within 20 minutes of creating it). I removed the temporary secret read permission from the EC2 role right after the measurement.
## References
- [2026-11-24 record](2026-11-24-client-tools-stage3.en.md)
- [2026-11-30 follow-up record](2026-11-30-client-tools-followup.en.md)
- [2026-12-06 overwrite and permissions record](2026-12-06-overwrite-permission-pcuser.en.md)
- [Stage 3 runbook](../stage3-runbook.en.md)
