# 2026-12-25 Real-hardware checks: `rclone sync` deletion, capacity-failure recovery, concurrent updates, and copies across remotes
🌐 **Language**: [日本語](2026-12-25-sync-capacity-concurrency-checks.md) | **English**
> **Class**: Sample measurement. I ran each operation once in one configuration and recorded success or failure, counts, error text, usage over time, and whether content hashes matched. No performance figures are recorded. IDs, account IDs, access point aliases, and IP addresses are masked.
In the 2026-12-24 review, readers could not use several items because they were marked "not measured". I ran the six items that real hardware can settle, once each. I did not measure recovery from snapshots, because it needs ONTAP administrator credentials (reason: out of scope).
## Environment
| Item | Value |
|---|---|
| benchmark_run_id | 20261225-v7 |
| Measurement date | 2026-12-25 (Japan time). The EC2 logs are UTC 2026-12-24 18:10 to 18:28. About 1 hour from creation to removal |
| Region | ap-northeast-1 |
| FSx for ONTAP configuration | An existing test file system (first generation `SINGLE_AZ_1`, throughput capacity 128 MBps, SSD 1,024 GiB). For this run only, I created two UNIX security-style volumes and deleted them at teardown (40 GiB and 2 GiB, both without storage efficiency; the 2 GiB volume does not grow automatically) |
| ONTAP version | Not read this time (I did not call the ONTAP REST API) |
| S3 Access Points settings | One per volume. The file system user is UNIX `root`, the network origin is VPC, and there is no access point policy |
| Client | EC2 t3.large, Amazon Linux 2023, in the same subnet as the file system. I mounted the same volume over NFS v4.1 to check results |
| Tools and versions | AWS CLI 2.38.0 (bundled in the AMI; the transfer client resolved to `crt` automatically), rclone 1.76.0, s5cmd 2.3.0, Mountpoint for Amazon S3 1.26.0 (`1.26.0+1.amzn2023` from the AMI repository) |
| Object size | Written in each section below (8 MiB to 3,000 MiB) |
| Concurrency | Each tool's defaults. The `s3api` runs in the capacity section sent one part at a time |
| Repetitions and aggregation | One run per operation. No aggregation |
| Measurement class | Sample measurement |
| Reproduction | Each section lists the operations I ran. The scripts are kept in a private location, so this record gives only the shape of the operations |
| Cleanup | I deleted the two volumes, two access points, the EC2 instance, the IAM role and instance profile, and the comparison bucket, and read each back with describe. The file system again has 35 volumes and 9 access points, as before creation. The tag search still lists one terminated EC2 instance |
## Deleting files that are not in the source (`rclone sync`)
I sent a source (a local directory on EC2 with 2 files) to a prefix on the access point with `rclone sync`. Then I wrote one file that is not in the source, and one directory with one file in it, into that prefix over NFS.
| Operation | Result |
|---|---|
| First `sync` | 2 files, `Copied (new)` |
| Checking the files written over NFS | `rclone lsf -R` listed the files and the directory written over NFS |
| `sync --dry-run` | It showed the 2 files written over NFS as `Skipped delete as --dry-run is set`, and counted `Deleted: 2 (files)` |
| Real `sync` | It printed `Deleted` for the 2 files written over NFS (`nfs-only.txt` and `nfs-dir/y.txt`). Over NFS, the 2 files and the directory `nfs-dir` were gone |
| Control: `rclone copy` | It left the file written over NFS in place |
`sync` deleted files that are not in the source, even when they were written over NFS. `--dry-run` showed the files to be deleted beforehand.
## `aws s3 cp --no-overwrite` above 8 MiB
I ran it with a 20 MiB random file (AWS CLI 2.38.0, transfer client `crt`).
| Operation | Result |
|---|---|
| `--no-overwrite` to an existing key | Exit code 1. `UploadPart` succeeded 3 times, and `CompleteMultipartUpload` failed with `NotImplemented` (A header you provided implies functionality that is not implemented). The debug log has one `PutObject` request model that carries `If-None-Match` (the position of the header `crt` actually sends cannot be read from the log) |
| `--no-overwrite` to a new key that does not exist | Exit code 1. The same `NotImplemented` |
| `list-multipart-uploads` after the failure | 0 entries in both cases. The debug log shows no `AbortMultipartUpload` (the internal work of `crt` does not appear in the log) |
| The file as seen over NFS | The file at the existing key stayed at 20,971,520 bytes. The file for the new key was not created |
A single 1 MiB `PutObject` had failed with `NotImplemented` (2026-11-24 and 2026-12-05). Above 8 MiB, the failure comes at the completion step, after all parts are sent.
## Capacity failure (a 2 GiB volume)
I created a 2 GiB (2,048 MB) volume and its access point, mounted it over NFS, and read usage with `df`. The SSD capacity of the file system is 1,024 GiB, and I did not read its free space during the run. AWS CLI (`crt`) hides the error text, so the error text comes from the runs that I issued one step at a time with `s3api`.
| Case | Result |
|---|---|
| Leave a 1,229 MiB file over NFS, then `aws s3 cp` an object of the same size | `AWS_ERROR_S3_NON_RECOVERABLE_ASYNC_ERROR` (sending 154 parts succeeded, then it failed). After the failure, `list-multipart-uploads` returned 0 entries |
| Delete the NFS file and rerun the same `aws s3 cp` | Succeeded |
| `aws s3 cp` of a 3 GiB object (larger than the volume) | Sending 384 parts succeeded, then it failed. Right after, `df` showed 2.0G used and 0 free (100%), and no file was visible over NFS. A few minutes later it was back to 1.3 MiB |
| `s3api`, 10 parts of 300 MiB (3,000 MiB), then `complete-multipart-upload` | All 10 parts were sent, and `df` did not change. Completion took about 62 seconds and failed with `ServiceUnavailable` (reached max retries: 2). Right after the failure, `df` showed 2.0G used and 0 free (100%), and 20 seconds later 1.5 MiB. After the failure, `list-multipart-uploads` returned 1 upload and `list-parts` returned 10 parts. `abort-multipart-upload` removed it, and the list showed 0 entries |
| Leave a 1,229 MiB file over NFS, then 5 parts of 246 MiB (1,230 MiB) and `complete-multipart-upload` | `ServiceUnavailable` (reached max retries: 2), after about 19 seconds. The upload and its 5 parts remained after the failure. The file stayed as it was |
| Delete that file over NFS, then run `complete-multipart-upload` again with the same upload ID | Succeeded (about 14 seconds). I did not resend the parts. The object size, 1,289,748,480 bytes, matched the total I sent. The upload list showed 0 entries |
- When the volume was short (I did not read the free space of the file system), the completion failed as `ServiceUnavailable`, not `InsufficientCapacity` (observed twice). I did not reproduce the `InsufficientCapacity` of the 2026-11-30 record (the message "Maximum storage capacity of file system has been reached") in this run.
- The parts did not show in the volume's usage (the `df` value was the same before and after sending parts).
- The parts remained after the completion failed. After I freed space, completing again with the same upload ID succeeded.
- During the completion, the volume was briefly at 100%.
## Concurrent updates (an NFS append and a `PutObject` overwrite)
I appended to one file over NFS with `echo >>` 200 times, every 0.05 seconds. About 1 second in, I overwrote the same key with a 20 MiB random file using `aws s3 cp`.
| Observation | Value |
|---|---|
| Final file size | 20,973,433 bytes (the overwriting file was 20,971,520 bytes) |
| SHA-256 of the first 20,971,520 bytes | Matched the overwriting file |
| Number of `nfs-line` lines in the final file | 150 (the 50 lines written before the overwrite are not there) |
| End of the file | `nfs-line-200` |
The S3 overwrite replaced the file, and the later NFS appends went to the replaced file. The content before the overwrite (the header line and the 50 earlier lines) is gone.
## Mountpoint 1.26.0 `--read-only`
I mounted the access point alias with `mount-s3 --read-only --region <region> <alias> <mount point>`.
| Operation | Result |
|---|---|
| Mount | Succeeded (exit code 0) |
| A 17-byte file and an 8 MiB file written over NFS | Both appeared in the listing and could be read. The SHA-256 of the 8 MiB file matched the value computed over NFS |
| A file written over NFS after the mount | It appeared in the listing 2 seconds later (I did not change the cache settings) |
| Writing | Both `touch` and `>` returned `Read-only file system` |
| Unmount | Succeeded (exit code 0) |
## Server-side copy across remotes
I copied a 256 MiB random object from a general purpose bucket to the access point with `rclone copyto --s3-storage-class FSX_ONTAP`. The client's sent and received bytes (the total of the default-route network interface) are the difference before and after the copy. Over a 10-second idle wait, the difference was 0 MiB.
| Setup | Client sent and received (MiB) | Content check |
|---|---|---|
| The bucket and the access point in one remote | 0 | SHA-256 matched |
| Two remotes with different settings (different names) | 531 | SHA-256 matched |
| The two remotes with `--server-side-across-configs` | 0 | SHA-256 matched |
Between remotes with different settings, the copy did not run on the server side, and the data went through the client (about twice the object size, 531 MiB, received plus sent).
## What I did not measure
- Whether a snapshot can restore an overwrite or a delete made through the S3 API (reason: out of scope; it needs ONTAP administrator credentials).
- When the space of incomplete parts comes back (reason: technically difficult; on a shared file system, other writes and deletes move usage by a large amount).
- The condition that returns `InsufficientCapacity` when a volume is short. The message in the 2026-11-30 record did not appear in this run (reason: out of scope).
- Repeated runs and other tool versions.
## References
- [Client request check of 2026-12-24](2026-12-24-client-request-check.en.md)
- [Follow-up checks of 2026-11-30](2026-11-30-client-tools-followup.en.md)
- [Cleanup record of 2026-12-21](2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.en.md)
