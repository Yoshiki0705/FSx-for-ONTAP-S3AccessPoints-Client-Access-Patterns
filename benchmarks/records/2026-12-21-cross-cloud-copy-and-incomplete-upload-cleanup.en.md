# 2026-12-21 rclone copy from another cloud, and cleaning up incomplete uploads

🌐 **Language**: [日本語](2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.md) | **English**

> **Category**: Sample run. One configuration, each operation once; only success or failure, counts and content hash matches are recorded. No performance numbers. IDs, account IDs, access point aliases and IP addresses are masked.

The rclone migration guides that AWS publishes move data from Google Drive, Dropbox and Azure Blob to an S3 bucket. I checked the case where the destination is an FSx for ONTAP volume instead. Access points do not support S3 Lifecycle, so I also wrote a script that cleans up incomplete multipart uploads ([abort-incomplete-uploads.sh](../../patterns/ingest/aws-cli/abort-incomplete-uploads.sh)) and ran it on real hardware.

## Environment

| Item | Value |
|---|---|
| benchmark_run_id | 20261221-v6 |
| Date | 2026-12-21 (operations at 10:37 to 10:38 UTC; about one hour from creation to cleanup) |
| Region | ap-northeast-1 |
| FSx for ONTAP configuration | Existing test file system (first generation `SINGLE_AZ_1`, throughput capacity 128 MBps, SSD 1,024 GiB). A 40 GiB UNIX security style volume was created for this check only and deleted at cleanup |
| ONTAP version | Not read this time (ONTAP REST was not called) |
| S3 Access Points | One. File system user UNIX `root`, network origin VPC, no access point policy |
| Client | EC2 t3.large, Amazon Linux 2023, same subnet as the file system. The same volume was mounted over NFS v4.1 to check the results |
| Tools and versions | rclone 1.76.0, AWS CLI 2.38.0 (bundled with the AMI) |
| Source | `storage/` in the public Google Cloud Storage bucket `cloud-samples-data` (7 files, 637 bytes), read without an account using rclone's `anonymous = true` |
| Repetitions and aggregation | Each operation once. No aggregation |
| Category | Sample run |
| Cleanup | Deleted the volume, the access point, EC2, the IAM role and instance profile, and the comparison bucket, and read each back with describe |

## Direct copy from Google Cloud Storage to an access point

The rclone configuration defined two remotes with environment variables: `gcs` (`type = google cloud storage`, `anonymous = true`) and `ap` (`type = s3`, `provider = AWS`, `env_auth = true`, `region = ap-northeast-1`).

| Operation | Result |
|---|---|
| Control: `rclone copy gcs:cloud-samples-data/storage ap:<comparison bucket>/gcs-import/storage` | Succeeded. 7 files, 637 bytes |
| `rclone copy gcs:cloud-samples-data/storage ap:<alias>/gcs-import/storage` | Succeeded. 7 `Copied (new)`, no errors |
| Mount over NFS, compute each file's md5, and compare with `rclone md5sum gcs:...` (the md5 that Cloud Storage returns) | All 7 files matched |
| `rclone sync` again in the same direction | Succeeded. `There was nothing to transfer`, 0 copies and 0 deletes |

Seen over NFS, the copied directory was owned by `root:daemon` with mode 777. The data went from Cloud Storage through the client to the access point, without going through an S3 bucket. The source was small (7 files); migrations with many files or large files were not measured (reason: out of scope; the goal was to check success or failure).

## Cleaning up incomplete uploads

Access points do not support Object Lifecycle ([Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html), read on 2026-12-21). On a bucket, the Lifecycle action `AbortIncompleteMultipartUpload` aborts incomplete uploads automatically ([S3 user guide](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpu-abort-incomplete-mpu-lifecycle-config.html)). The same compatibility table lists `ListMultipartUploads` and `AbortMultipartUpload` as supported. The script uses these two operations to list uploads that started before a given age, and aborts them only with `--apply`.

Each upload was created with `create-multipart-upload`, given one 5 MiB part, and left incomplete.

| Operation | Result |
|---|---|
| Control: create one on the comparison bucket, then `--older-than-hours 0 --apply` | Aborted 1. Exit code 0. The listing afterwards showed 0 |
| Create two on the access point, then `list-multipart-uploads` | 2 |
| Look over NFS for the directory of the key prefix | The directory did not exist |
| `--older-than-hours 24` (list only) | 0. Uploads that had just started were not selected |
| `--older-than-hours 0` (list only) | Printed 2 as `would-abort`. The listing afterwards still showed 2 |
| `--older-than-hours 0 --apply` | Aborted 2. Exit code 0 |
| `list-multipart-uploads` after the abort | 0 |

When the space returns after the abort was not measured (reason: technically difficult; as in the [2026-12-06 record](2026-12-06-unmeasured-items-recheck.en.md#when-the-space-of-incomplete-parts-returns), other writes move the usage of the shared file system by large amounts). A scheduled runner (an EventBridge schedule, for example) was not built (reason: out of scope).

## Cleanup result

EC2 was `terminated`, the volume `VolumeNotFound`, the access point not found, the IAM role and instance profile `NoSuchEntity`, and the comparison bucket 404. The only item left in the tag search was the terminated EC2 instance.

## References

- [Migrate data from Google Drive to Amazon S3 using Rclone](https://aws.amazon.com/blogs/storage/migrate-data-from-google-drive-to-amazon-s3-using-rclone/)
- [rclone Google Cloud Storage backend](https://rclone.org/googlecloudstorage/)
- [Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)
- [Configuring a bucket lifecycle configuration to delete incomplete multipart uploads](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpu-abort-incomplete-mpu-lifecycle-config.html)
