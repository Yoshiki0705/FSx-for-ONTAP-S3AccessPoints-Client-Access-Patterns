# 2026-12-05 Transfer Family and AWS CLI 2.43.2 on real hardware
🌐 **Language**: [日本語](2026-12-05-transfer-family-and-awscli-2-43-2.md) | **English**
> **Classification**: Sample measurement. One run per operation in one configuration. Only success or failure and whether the content hash matched are recorded. No performance figures. IDs, account IDs, access point aliases, the source IP and the endpoint IP are not shown.
## Environment
| Item | Entry |
|---|---|
| benchmark_run_id | 20261205-1300 |
| Measured on | 2026-12-05 22:15 to 22:49 (Japan time). Time from creation to removal |
| Region | ap-northeast-1 |
| FSx for ONTAP layout | An existing verification file system (first generation `SINGLE_AZ_1`, 128 MBps throughput capacity, 1,024 GiB SSD). A 20 GiB UNIX security style volume was created only for this check and deleted at removal |
| ONTAP version | Not read this time (the ONTAP REST API was not called). On the same file system it was 9.19.1P4 on 2026-11-27, and 9.19.1P4D1 on another file system on 2026-11-30 |
| S3 Access Points settings | File system user is UNIX `root`. No access point policy. Two were created: a VPC network origin (for the AWS CLI run and as the side Transfer Family is refused on) and an internet network origin (for the Transfer Family operations) |
| Client | AWS CLI run: EC2 t3.large, Amazon Linux 2023 (kernel 6.18), in the same subnet as the file system. SFTP run: OpenSSH `sftp` (major version 10) on the operator's Mac |
| Tools and versions | AWS CLI 2.43.2 (official zip, called from `/usr/local/bin` at the front of `PATH`; the AMI's 2.38.0 was not called), s5cmd 2.3.0, rclone 1.76.0, Mountpoint for Amazon S3 1.25.0. Transfer Family is the managed service as of 2026-12-05 (no version) |
| Object size | AWS CLI: 1 MiB, 64 MiB, 256 MiB (random). SFTP: 1 MiB and 512 KiB (random) |
| Parallelism | Each tool's default. `sftp` used one connection |
| Repetitions and aggregation | One run per operation. No aggregation |
| Measurement class | Sample measurement |
| Transfer Family setup | SFTP only, domain S3, two service-managed users (one SSH key; the home directory is a logical directory under an access point alias prefix). The endpoint is hosted in the VPC with an Elastic IP and exposed; the security group allows only the operator's source IP on port 22. The service IAM role allows reads and writes on the two access points only |
| Reproduction | AWS CLI: `stage3-setup.sh`, `stage3-measure.sh --case control`, `--case aws-cli`, `--case server-side-copy`, `stage3-export-evidence.sh` and `stage3-teardown.sh` from the [stage 3 runbook](../stage3-runbook.en.md). Transfer Family: the steps in the AWS [documentation](https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html) (a logical directory mapped to the alias). One `sftp -b` batch per operation |
| Cleanup | All created resources were deleted and read back with describe. See [Cleanup result](#cleanup-result) |
## AWS CLI 2.43.2 results
The same cases as the 2026-11-24 record (AWS CLI 2.38.0), with the same scripts. The differences are the AWS CLI version and the EC2 type (c6in.xlarge to t3.large).
| Operation | General purpose bucket (control) | Access point (alias) | Access point (ARN) |
|---|---|---|---|
| `aws s3 ls`, `cp` (1 MiB and 64 MiB), `sync`, `rm` | Succeeded | Succeeded | Succeeded |
| Hash after fetching the 64 MiB object | Matched | Matched | Matched |
| `aws s3 cp --no-overwrite` | Succeeded | Failed with `NotImplemented` (A header you provided implies functionality that is not implemented) | Failed, same error |
Success and failure matched the AWS CLI results of the 2026-11-24 record. The `--no-overwrite` error name is the same.
Server-side copy (a 256 MiB object from a general purpose bucket to the access point alias):
| Copy method | Result | Content hash | Bytes sent and received (client NIC difference) |
|---|---|---|---|
| `aws s3api copy-object` (control) | Succeeded | Matched | 25,062 |
| `aws s3 cp` (default) | Succeeded | Matched | 268,423 |
| `aws s3 cp --copy-props none` | Succeeded | Matched | 259,528 |
| Reference: fetch, then upload from standard input | Succeeded | Matched | 550,255,429 |
- The byte counts sit at the edge of the 2026-11-24 record's criterion (data did not pass through the client if the bytes are under 0.1% of the object size). 0.1% of 256 MiB is 268,435 bytes, and the 268,423 bytes of `aws s3 cp` (default) are 12 bytes under it. The same operation on 2026-11-24 was 236,963 bytes.
- The `s5cmd` copy in the same run succeeded and its hash matched. The `rclone copyto` copy did not run as intended, because the `rclone` config file had not been created in this run (`didn't find section in config file`), so `InvalidStorageClass` was not observed. These two are outside this record; see the 2026-11-24 and 2026-11-30 records.
## Transfer Family results
One `sftp -b` run per operation. "SFTP message" is what the client printed. Which S3 API error the service received behind it was not checked, because CloudTrail was not read.
Access point (internet origin, user 1)
| Operation | `sftp` exit code | Result and SFTP message |
|---|---|---|
| List the root | 0 | Succeeded |
| Upload 1 MiB (`put`) | 0 | Succeeded |
| Download (`get`) | 0 | Succeeded. SHA-256 matched the source |
| Rename (`rename`) | 1 | Failed: `Operation unsupported` |
| Upload under a temporary name, then rename (`put`, `rename`) | 1 | The `put` succeeded and left the temporary file; the `rename` failed with `Operation unsupported` |
| Upload 512 KiB, then append the rest (`reput`) | 1 | Failed: `dest open ... Operation unsupported`. The 512 KiB file before the append stayed as it was |
| Create and remove a directory (`mkdir`, `rmdir`) | 0 | Succeeded |
| Upload under another name (`put`) | 0 | Succeeded |
| Overwrite an existing key (`put`) | 0 | Succeeded. The hash of the fetched content matched the new content |
| Delete (`rm`) | 0 | Succeeded |
Access point (VPC network origin, user 2)
| Operation | `sftp` exit code | Result and SFTP message |
|---|---|---|
| List the root | 0 | `readdir("/"): Permission denied` (the command's exit code was 0) |
| Upload 1 MiB (`put`) | 1 | Failed: `dest open ... Permission denied` |
## Results and discussion
- Going from AWS CLI 2.38.0 to 2.43.2 did not change success or failure for what was measured (list, upload, download, sync, delete, `--no-overwrite`, server-side copy). Versions 2.39.0 to 2.42.x were not measured.
- Through Transfer Family, SFTP could upload, download, delete, create directories and overwrite an existing key. Rename, upload-then-rename and append failed with `Operation unsupported`. This matches what the AWS Transfer Family documentation says about rename and append being unsupported.
- An access point with a VPC network origin returned `Permission denied` to a Transfer Family user for both listing and upload. This matches the documentation saying a VPC-origin access point denies Transfer Family requests.
- An SFTP client that uploads under a temporary name fails at the rename and leaves the temporary file on the volume. The AWS documentation asks to disable temporary-name uploads in WinSCP. WinSCP was not used here.
## Not measured
- Uploads of 5 GiB or more through Transfer Family. A 5.5 GiB upload was measured once on 2026-12-06 and succeeded ([record](2026-12-06-unmeasured-items-recheck.en.md)).
- FTP, FTPS, AD authentication and custom identity providers.
- SFTP clients other than OpenSSH, such as WinSCP.
- Parallel transfers, performance and elapsed time.
- The error the S3 API returned behind the service (CloudTrail was not read).
- The ONTAP version (not read this time).
- AWS CLI 2.39.0 to 2.42.x.
## Cleanup result
Before removal, the client logs, hashes, byte counts and the describe output of each resource were moved to a private location (37 files). The SFTP logs and the temporary SSH key stayed on the operator's Mac, and the key was deleted after removal. Removal started at 22:26 on the Transfer Family side and ran from 22:45 to 22:49 for the rest (Japan time). Each resource was read back with describe.
| Resource | Read-back |
|---|---|
| Two Transfer Family users and the server | `ResourceNotFoundException` (server). The list returned 0 servers |
| Elastic IP | `InvalidAllocationID.NotFound` |
| Security group | `InvalidGroup.NotFound` |
| Transfer Family IAM role | `NoSuchEntity` |
| S3 Access Points (two) | 0 names starting with `s3apbench-20261205` in the list |
| Dedicated volume | `VolumeNotFound` |
| EC2 | `terminated` |
| Client IAM role and instance profile | `NoSuchEntity` |
| S3 bucket | 404 |
A tag search (`Run=20261205-1300`) still showed one terminated EC2 instance. A terminated instance stays in tag search for a while.

## Addendum (2026-12-24): additions from the raw logs

This adds what the body above does not say about the AWS CLI 2.43.2 debug logs, taken from the client logs in a private location (not published). The measured results in the body are unchanged. Each item ran once.

| Item | Condition | What the logs show |
|---|---|---|
| Transfer client used for the 64 MiB upload | AWS CLI 2.43.2. `aws s3 cp --debug` of 64 MiB, once each to the general purpose bucket, the access point alias, and the ARN | All three print `Auto resolved s3 transfer client to: crt`. The debug log has one `PutObject` request each and no `CreateMultipartUpload` or `UploadPart` request. The number of parts cannot be read from this log. The "8 parts" for 2.38.0 in the body was not confirmed for 2.43.2 |
| `--no-overwrite` request and error (access point) | AWS CLI 2.43.2. A 1 MiB file to a key created by the preceding `cp`. Once each for the alias and the ARN | `PUT /awscli/1m.bin` with `If-None-Match: *`. The response is `NotImplemented` (`A header you provided implies functionality that is not implemented`). The CLI prints `upload failed: ... An error occurred (NotImplemented) when calling the PutObject operation: A header you provided implies functionality that is not implemented` |
| `--no-overwrite` response (general purpose bucket) | The same conditions, once against the general purpose bucket | The same `If-None-Match: *` is sent, and the response is HTTP 412 `PreconditionFailed` (`At least one of the pre-conditions you specified did not hold`, with `Condition` set to `If-None-Match`). The CLI debug log has `warning: Skipping file <local path> as it already exists on s3://<bucket>/awscli/1m.bin`. The exit code is 0. The "Succeeded" for the general purpose bucket in the body's table is the result of skipping an existing key |

- What the access point answers with `NotImplemented` is a `PutObject` that carries `If-None-Match: *`. The same request to the general purpose bucket returned HTTP 412 because the key already existed, and the AWS CLI skipped the existing key and exited with code 0.
