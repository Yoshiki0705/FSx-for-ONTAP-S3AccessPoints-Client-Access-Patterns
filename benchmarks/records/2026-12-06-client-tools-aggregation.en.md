# 2026-12-06 Collecting data into FSx for ONTAP from client tools (real-hardware check)
🌐 **Language**: [日本語](2026-12-06-client-tools-aggregation.md) | **English**
> **Class**: Sample run. One configuration, each operation run once; only success or failure, counts, and content hash matches were recorded. No performance numbers were recorded. IDs, the account ID, and access point aliases are redacted.

I pointed s5cmd, rclone, rclone mount, and File Mover Express at an access point attached to an FSx for ONTAP volume. Each tool put data into the volume, and I checked the result over an NFS mount of the same volume. The aim was to see whether NFS and SMB users can use the data that the tools put in, as it is.
## Environment
| Item | Entry |
|---|---|
| benchmark_run_id | 20261206-tools |
| Date | 2026-12-06 11:25–11:41 (JST), from creation to removal |
| Region | ap-northeast-1 |
| FSx for ONTAP configuration | The existing test file system (first generation `SINGLE_AZ_1`, throughput capacity 128 MBps, SSD 1,024 GiB). I created a 20 GiB UNIX security style volume for this check only and deleted it at teardown |
| ONTAP version | Not read this time (the ONTAP REST API was not called) |
| S3 Access Points settings | One. Network origin VPC, file system user UNIX `root`. No access point policy |
| Client | EC2 t3.large, Amazon Linux 2023 (kernel 6.18), in the same subnet as the file system. The same volume was mounted over NFS v4.1 to check results |
| Tools and versions | s5cmd 2.3.0, rclone 1.76.0 (`rclone mount` ran with fuse3), File Mover Express 1.2.0 (Linux CLI; credentials from the instance role through the named profile `default`), AWS CLI 2.38.0 (control and checks) |
| Object sizes | s5cmd: 5,000 of 4 KiB and 20 of 64 MiB. rclone: 200 files from 1 B to about 128 KiB, 50 of 1 MiB, and one text file. rclone mount: a few bytes to 3 MB. File Mover Express: 1 MiB, 100 MiB, and a text file |
| Concurrency | Each tool's default |
| Repetitions and aggregation | Each operation once; no aggregation |
| Measurement class | Sample run |
| Reproduction | Resources were created with `stage3-setup.sh` from the [stage 3 runbook](../stage3-runbook.en.md), and the commands in each section below ran through SSM Run Command. Evidence was exported with `stage3-export-evidence.sh` and resources removed with `stage3-teardown.sh` |
| Cleanup | Deleted the volume, the access point, the EC2 instance, the IAM role and instance profile, and the comparison bucket, and read each back with describe. The tag search still listed the terminated EC2 instance; `describe-instances` showed `terminated` |
## s5cmd: putting many files into the volume
| Operation | Result |
|---|---|
| `s5cmd cp 'small/*' s3://<alias>/v1/small/` (5,000 of 4 KiB) | Exit code 0, 0 lines on stderr. 5,000 with `s5cmd ls` and 5,000 over NFS. All 5,000 SHA-256 values matched the source |
| 20 of 64 MiB | Exit code 0. 20 over NFS, all SHA-256 values matched |
| Owner and mode seen over NFS | `root:daemon`, 644 |
| `cp` of the same 5,000 again (overwrite) | Exit code 0, no errors |
| `cp -n` (do not overwrite existing keys) | Exit code 0. 0 transferred, 0 errors (all skipped as existing) |

`aws s3 cp --no-overwrite` fails because it sends a conditional write header ([2026-11-24 record](2026-11-24-client-tools-stage3.en.md)). s5cmd `-n` did not fail this time and skipped the existing keys. I did not check in the log which API s5cmd used to check existence.
## rclone: syncing a local directory into the volume
In place of a migration source such as Dropbox, I synced a directory on the EC2 instance (251 files) to the access point with `rclone sync`.

| Run | Condition | Transferred | Deleted | Errors |
|---|---|---|---|---|
| 1 | Initial | 251 | 0 | 0 |
| 2 | No change | 0 | 0 | 0 |
| 3 | One file changed, one added, one deleted | 2 | 1 | 0 |
| 4 | No change | 0 | 0 | 0 |

- After the sync, 251 files were visible over NFS and all SHA-256 values matched.
- rclone stored the source file's modification time in the object's user metadata (`mtime`), and `rclone lsl` returned the original time (2026-01-02 03:04:05). The modification time seen over NFS was the upload time. NFS and SMB users do not see the original modification time.
- By default `rclone check` could not compare hashes (`251 hashes could not be checked`); with `--size-only`, 251 files matched. I think the later syncs detected changes correctly because they compared size and the modification time stored in metadata (I did not read rclone's internals).
- A file written over NFS could be fetched from the access point with `rclone copy`.
## rclone mount: using the volume as a drive from a client
I mounted with `rclone mount ap:<alias>/v3 /mnt/rc --vfs-cache-mode writes` and ran the following.

| Operation | Result |
|---|---|
| Create, append, rewrite in the middle of a file | Succeeded. Over NFS the rewritten content (`LINE1`, `line2`) was visible |
| Create a directory and write in it | Succeeded |
| Rename an uploaded file | Succeeded. rclone's log shows a server-side copy inside the same access point followed by a delete (`Copied (server-side copy)`, `Deleted`) |
| Rename an uploaded directory | Succeeded. Each file inside was server-side copied and deleted. Over NFS it appeared at the new path, and the SHA-256 matched |
| Overwrite an existing file | Succeeded |
| Delete | Succeeded |
| `chmod 600` | The command succeeded, but the mode seen over NFS stayed 644 |
| Symbolic link | Failed (`Input/output error`; the log says symlinks are not supported without `--links`) |
| Empty directory | A directory that was renamed and emptied before upload was not visible over NFS |
| Read through the mount a file written over NFS | Succeeded (`--dir-cache-time 5s`) |

A rename runs in two steps, a copy and a delete. If it fails midway, both names can remain or one can disappear. Seen from NFS, the file is re-created as a different file.
## File Mover Express: ingesting media into the volume
| Operation | Result |
|---|---|
| `filemoverexpress validate-credentials` | Succeeded |
| Upload (1 MiB, 100 MiB, text; checksums `md5-hex` and `xxhash64`) | All failed with `InvalidStorageClass: The storage class you specified is not valid` (`PutObject` and `CreateMultipartUpload`) |
| Rerun with `storageClass` in the config set to `FSX_ONTAP`, `fsx_ontap`, or empty | All failed the same way. The log says the storage class is invalid or missing, so standard is used |
| Put a file in the hot folder | Same failure. The daemon scheduled a retry |
| Download (three files put by AWS CLI) | Succeeded. All SHA-256 values matched. The SDK skipped response validation because the response had no supported checksum |

As a control, I ran AWS CLI `put-object` against the same access point.

| `--storage-class` | Result |
|---|---|
| Not given | Succeeded |
| `STANDARD` | Failed (`InvalidStorageClass`) |
| `FSX_ONTAP` | Succeeded |

In the File Mover Express source (GitHub main branch, `src/cli/core/transfer-api/upload.go`, read on 2026-12-06), the configured storage class is converted to one of eight AWS classes, anything else becomes `STANDARD`, and it is always sent with the upload. So with 1.2.0 configuration alone, you cannot upload to an FSx for ONTAP access point. Downloads work.
## Cleanup result
I read back the volume, the access point, the IAM role, and the comparison bucket as gone with describe and head calls. The EC2 instance showed `terminated`.
## References
- [2026-11-24 record](2026-11-24-client-tools-stage3.en.md)
- [Stage 3 runbook](../stage3-runbook.en.md)
- [File Mover Express (awslabs/filemoverexpress)](https://github.com/awslabs/filemoverexpress)

## Addendum (2026-12-24): additions from the raw logs

This adds the output of `rclone sync` and `s5cmd cp -n` that the counts in the body above come from, taken from the client logs in a private location (not published). The measured results in the body are unchanged. Each item ran once.

| Item | Condition | What the logs show |
|---|---|---|
| The four `rclone sync` logs | rclone 1.76.0. From a local directory of 251 files to the access point. Runs 1 to 4 (the same order as the body's table) | Run 1: 251 lines of `Copied (new)`. Runs 2 and 4: `There was nothing to transfer`. Run 3: three lines, `c/new.txt: Copied (new)`, `a/f1.dat: Copied (replaced existing)`, and `a/f2.dat: Deleted`. The file deleted locally (`a/f2.dat`) was also `Deleted` at the destination |
| Output of `s5cmd cp -n` | s5cmd 2.3.0. The same 5,000 files (4 KiB) again from the local directory. Run 1 | 0 lines on stdout, 0 lines on stderr, exit code 0. No line says that files were skipped. The log does not show which API checked for existence |

- `rclone sync` deletes files at the destination that are not in the source. The one deletion in run 3 is this. To avoid deleting, use `rclone copy` (as the rclone documentation says; this record did not compare against `rclone copy`).
