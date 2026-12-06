# rclone mount: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: File operation behavior is confirmed from the official documents (`D`, 2026-12-06). Behavior against FSx for ONTAP access points was measured once per operation on 2026-12-06 (`M`). Measured: with `--vfs-cache-mode writes`, create, append, rewrite in the middle, rename, overwrite, and delete succeeded, and the same content was visible over NFS. `chmod` was not reflected and symbolic links failed.

## Overview and target use cases

Mount the volume behind an access point as a drive from a client. Even where NFS and SMB cannot reach that client, it opens volume files over S3 HTTPS, and what it writes goes into the same volume. A comparison with other tools is in the [collecting table in the use cases](../../../docs/use-cases.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap). If NFS or SMB can reach the client, they have no file operation constraints of this kind.

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [Playbook note on S3 Access Points constraints](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese). They are not copied into this page.

## Architecture and flow

rclone turns file operations into S3 API calls. With `--vfs-cache-mode writes`, writes are buffered on local disk and then uploaded, which supports normal file operations ([rclone mount documentation](https://rclone.org/commands/rclone_mount/), read on 2026-12-06). Rename ran as a server-side copy inside the same access point followed by a delete (measured on 2026-12-06).

## Setup steps

The remote is configured as in the [rclone pattern](../../ingest/rclone/README.en.md) (`provider = AWS`, `force_path_style = false`). Mount as follows.

```bash
rclone mount ap:<alias>/<prefix> /mnt/rc --vfs-cache-mode writes --daemon
```

## Verification steps

As a control that should succeed, first list with `rclone lsf ap:<alias>/`. After mounting, create, append, rename, and delete, then check the result over an NFS mount of the same volume. The steps and results are in the [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md#rclone-mount-using-the-volume-as-a-drive-from-a-client).

## Known constraints

- `chmod` succeeds as a command, but the mode on the volume did not change.
- Symbolic links could not be created without `--links`.
- Empty directories do not persist. The rclone documentation says bucket-based storage such as S3 cannot store empty directories, and that on S3 they can be kept with a directory marker option (I did not try markers).
- Rename runs in two steps, a copy and a delete. A failure midway can leave both names. Seen from NFS, the file is re-created as a different file.
- The rclone documentation warns against sharing one cache between two rclone processes.

## How to choose

| Item | Content |
|---|---|
| Suited to | Opening and editing volume files from clients that NFS and SMB cannot reach |
| Constraints | The known constraints above. Not tried from a client outside the VPC (that needs an access point with internet network origin) |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

Unmount with `fusermount3 -u /mnt/rc` (Linux). Check in the log that no writes are still waiting in the cache for upload before unmounting.

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| File operation behavior | `D` | [rclone mount documentation](https://rclone.org/commands/rclone_mount/), 2026-12-06 |
| Setup steps | `M` | [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md) |
| Verification steps | `M` | [2026-12-06 record](../../../benchmarks/records/2026-12-06-client-tools-aggregation.en.md) |
