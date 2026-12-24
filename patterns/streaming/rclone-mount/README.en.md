# rclone mount: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: File operation behavior is confirmed from the official documents (`D`, 2026-12-24). Behavior against FSx for ONTAP access points was measured once per operation on 2026-12-06 (`M`). `M` means I ran it myself, `D` means an official document says so, and `C` means neither (see the [legend](../../../docs/compatibility-matrix.en.md)). The measured conditions are only these: mounting an access point with VPC network origin from an EC2 instance (Amazon Linux 2023, fuse3) in the same subnet as the volume. With `--vfs-cache-mode writes`, create, append, rewrite in the middle, rename, overwrite, and delete succeeded, and the same content was visible over NFS. Reading from the mount a file written over NFS succeeded with `--dir-cache-time 5s`. `chmod` was not reflected and symbolic links failed.

## Overview and target use cases

Mount the volume behind an access point as a drive from a client. The intended use is a client that cannot reach the volume over NFS or SMB: it opens volume files over S3 HTTPS, and what it writes goes into the same volume. This repository did not measure running it from a local terminal (Windows, macOS) or against an access point with internet network origin (reason: out of scope; the record's purpose is to check success or failure). The SMB and NTFS records that the Playbook's locator of confirmed results lists cover file reads and permissions, and do not include running `rclone mount` from a client. `--daemon` does not work on Windows (the rclone documentation says Windows runs in the foreground only and the flag is ignored; read on 2026-12-24).<!-- spoke-checked: protocol -->

A comparison with other tools is in the [per-tool results table](../../../docs/tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap). If NFS or SMB can reach the client, they have no file operation constraints of this kind.

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [S3 Access Points constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) in the Playbook (FSx-for-ONTAP-Adoption-Playbook, the parent index of this repository, which holds the S3 Access Points specification and limits). They are not copied into this page.

On Linux, install fuse3 (the record's environment was Amazon Linux 2023, and `rclone mount` ran with fuse3).

## Architecture and flow

rclone turns file operations into S3 API calls. With `--vfs-cache-mode writes`, a file opened write-only or read-write is first buffered on the client's local disk. After the file is closed, it is uploaded once it has not been accessed for `--vfs-write-back` (default 5 seconds). A failed upload is retried at intervals of up to 1 minute. A file that had not been uploaded when rclone quit or died is uploaded the next time rclone starts with the same flags ([rclone mount documentation](https://rclone.org/commands/rclone_mount/), read on 2026-12-24). I did not measure this wait or the retries on a real environment (reason: out of scope).

Rename ran as a server-side copy inside the same access point followed by a delete (measured on 2026-12-06).

## Setup steps

The remote is configured as in the [rclone pattern](../../ingest/rclone/README.en.md) (`provider = AWS`, `force_path_style = false`). Mount as follows.

| Value | Meaning | How to get it |
|---|---|---|
| `ap` | The name of the `[ap]` section in the rclone config file, created in "Config file" of the [rclone pattern](../../ingest/rclone/README.en.md) | Create it by the steps in that pattern. If you use another name, replace `ap:` in the commands with it |
| `<alias>` | The access point alias (of the form `<name>-<metadata>-ext-s3alias`) | The same command as in the "Values to replace" table of the [AWS CLI pattern](../../ingest/aws-cli/README.en.md) |
| `<region>` | The Region of the access point; I measured `ap-northeast-1`. Put this value in `region` of `[ap]` in the config file | The FSx for ONTAP console, or what you specified when you created the file system |
| `<prefix>` | The first part of the key that corresponds to a directory in the volume | You choose it |
| `/mnt/rc` | The mount point directory | Create an empty directory first (`sudo mkdir -p /mnt/rc`, then `chown` it to your user). The rclone documentation says to give an empty existing directory on Linux, macOS and FreeBSD. I did not record how the mount point was prepared during the measurement |

```bash
# Basic mount
rclone mount ap:<alias>/<prefix> /mnt/rc --vfs-cache-mode writes --daemon
# When reading files written outside this mount, such as over NFS (set the directory cache to 5 seconds)
rclone mount ap:<alias>/<prefix> /mnt/rc --vfs-cache-mode writes --dir-cache-time 5s --daemon
```

The default directory cache time is 5 minutes, and changes made outside the VFS (over NFS or by another rclone) are not visible until that cache expires. If the backend supports polling for changes, they become visible at the `--poll-interval` (default 1 minute) instead (rclone mount documentation; I did not check whether S3 supports polling). Reading from the mount a file written over NFS succeeded with `--dir-cache-time 5s` (once). I did not measure what is visible with the default 5 minutes (reason: out of scope).

To check the delay in your own environment, create a new file over NFS, then repeat `ls /mnt/rc/<prefix>` on the mount every few tens of seconds and measure how long it takes to appear. To drop the cache immediately, send `SIGHUP` to rclone (`kill -SIGHUP $(pidof rclone)`; this is from the rclone documentation and I did not run it).

## Verification steps

On your own access point, check in this order.

1. Control (operate the same access point without the mount and confirm that it succeeds): `aws s3api list-objects-v2 --bucket <alias> --max-keys 1` and `rclone lsf ap:<alias>/` succeed. If they fail, check the IAM permissions, the remote's `region`, and the spelling of the alias.
2. Mount with the setup command, and `ls /mnt/rc` succeeds.
3. `echo hello > /mnt/rc/check.txt`, `echo more >> /mnt/rc/check.txt`, `mv /mnt/rc/check.txt /mnt/rc/renamed.txt` and `rm /mnt/rc/renamed.txt` succeed. Before and after the rename, mount the same volume over NFS and confirm that the file content and SHA-256 match.

If all three succeed and the NFS view matches, it behaves as in the record (the record has one run each; [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md#rclone-mount-using-the-volume-as-a-drive-from-a-client)). The commands in this procedure are the same kind of operations as the record's, and were not run in this exact form.

## Known constraints

- `chmod` succeeds as a command, but the mode seen over NFS did not change.
- Symbolic links could not be created on the default mount (`Input/output error`). The rclone documentation lists `--vfs-links` (effective in the mount's VFS only) and `--links` (effective across rclone). I did not measure with either (reason: out of scope).
- A directory whose contents were removed after a rename, before upload, was not visible over NFS. I did not measure creating an empty directory and leaving it (reason: out of scope). The rclone documentation says bucket-based storage such as S3 cannot store empty directories, and that they can be kept with a directory marker option (I did not try markers).
- Rename runs in two steps, a copy and a delete. I think a failure midway can leave both names or lose one of them (I did not cause a failure). Seen from NFS, the file is re-created as a different file.
- The rclone documentation says that running two rclone processes that share the same VFS cache against the same or overlapping remotes can corrupt data. Give each rclone its own `--cache-dir`. I did not measure this combination (reason: out of scope).

## How to choose

| Item | Content |
|---|---|
| Suited to | Opening and editing volume files from clients that NFS and SMB cannot reach. I measured only an EC2 instance (Linux) in the same subnet as the volume |
| Constraints | The known constraints above. Clients outside the VPC and access points with internet network origin are not measured (reason: out of scope) |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

Confirm that no writes are still waiting for upload, then unmount with `fusermount3 -u /mnt/rc` (Linux). Close files that are being written and wait longer than `--vfs-write-back` (default 5 seconds). I confirmed completion of an upload by mounting the same volume over NFS and checking that the file size and SHA-256 match the original (record). I did not measure confirming it from the mount's log or from rclone's internal queue (reason: out of scope). When the unmount fails (for example the mount point is busy), the rclone documentation says the user has to stop it manually.

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| File operation behavior | `D` | [rclone mount documentation](https://rclone.org/commands/rclone_mount/), 2026-12-24 |
| Setup steps | `M` | [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md) |
| Verification steps | `M` | [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md) |
