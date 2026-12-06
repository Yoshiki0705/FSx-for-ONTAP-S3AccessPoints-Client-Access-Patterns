# 2026-11-30 client tool follow-up checks
🌐 **Language**: [日本語](2026-11-30-client-tools-followup.md) | **English**
> **Class**: A sample run. I checked, once each, items left open in the [2026-11-24 record](2026-11-24-client-tools-stage3.en.md) and the [2026-11-27 record](2026-11-27-client-tools-additional.en.md). The environment differs from those two records (see the environment table). No performance numbers were recorded. IDs, the account ID, and access point aliases are redacted.
## Environment
| Item | Entry |
|---|---|
| Date | 2026-11-30 (UTC) |
| Region | ap-northeast-1 |
| FSx for ONTAP configuration | First generation `SINGLE_AZ_1`, throughput capacity 128 MBps. A 20 GiB volume with the UNIX security style, and an access point attached with UNIX `root` |
| ONTAP version | 9.19.1P4D1 |
| Client | EC2 t3.large, Amazon Linux 2023 (kernel 6.18), same subnet as the file system |
| Tools and versions | AWS CLI 2.38.0, s5cmd 2.3.0, rclone 1.76.0, Mountpoint for Amazon S3 1.24.0 (the same as the earlier records) |
| Repetitions and aggregation | One per operation unless noted. No aggregation |
| Measurement class | Sample run |
| Difference from the earlier records | The EC2 instance (c6in.xlarge) and its volume used in the two earlier records were deleted. This is therefore a different file system of the same type. The tool versions are the same |
## s5cmd copy from a bucket to an access point (6 GiB)
I copied a 6 GiB object from a bucket to the access point with `s5cmd cp` and read the CloudTrail data events.
| Item | Result |
|---|---|
| API issued | One `CopyObject` (user agent `aws-sdk-go`) |
| Result | `InvalidRequest`. The message was "copy source is larger than the maximum allowable size for a copy source: 5368709120" |
`s5cmd` tried `CopyObject`, not a multipart copy. The [2026-11-24 record](2026-11-24-client-tools-stage3.en.md#server-side-copy-results) could not tell whether s5cmd used `CopyObject`, because the s5cmd log shows no API names. For 6 GiB, where I read CloudTrail, the API name is now settled. I did not read CloudTrail for the 256 MiB copy.
## rclone check result
For a 64 MiB object, I read the output of `rclone check -vv` and the object information returned through the access point.
| Item | Result |
|---|---|
| Debug lines | `Dst hash empty - aborting Src hash check`, `OK - could not check hash` |
| Final counts | `0 differences found`, `1 hashes could not be checked`, `1 matching files` |
| ETag through the access point | `<hex>-1` (not a 32-digit hexadecimal MD5) |
| `md5chksum` metadata | None (single-part upload) |
In the rclone v1.76.0 source (`fs/operations/check.go`, `fs/operations/operations.go`, and the S3 backend's `setMD5FromEtag`), a pair with matching sizes whose source or destination hash is empty is counted under "hashes could not be checked" and treated as a match. `0 differences` does not show that the contents are equal. Comparing contents needs another method that can return a hash.
## Behavior with force_path_style = true
`lsf` and `copyto` succeeded with `force_path_style = true`. The request Host header was the virtual-hosted name (`<alias>.s3.ap-northeast-1.amazonaws.com`). The 2026-11-24 record measured only `false`. In this environment `true` also reached the alias (once each).
## Reference that overlaps download and upload for 6 GiB
With `aws s3 cp s3://<bucket>/big - | aws s3 cp - s3://<access point>/ref --expected-size 6442450944`, I downloaded and uploaded 6 GiB (6,442,450,944 bytes).
| Item | Result |
|---|---|
| Client sent plus received | 13,244,529,918 bytes (about 2.06 times the object) |
| Hash | SHA-256 matched |
| Attempt 1 | `CompleteMultipartUpload` returned `ServiceUnavailable` three times and failed (768 `UploadPart` calls had succeeded) |
| Attempt 2 | `CompleteMultipartUpload` failed with `InsufficientCapacity` ("Maximum storage capacity of file system has been reached") |
| Attempt 3 | Succeeded (the result in the first two rows) |
In attempts 1 and 2 the 6 GiB source file was still on the volume, so there was not enough free space for the object. After I deleted the source file from the volume, the same command succeeded. The only change was the source file, and the error message of attempt 2 ("Maximum storage capacity of file system has been reached") points to a lack of capacity, so I concluded that the cause was a lack of free space. I did not vary any other condition. One observation each.
## Incomplete multipart upload and space usage
To avoid deduplication effects, I sent 20 distinct random 100 MiB parts (2,000 MiB in total), left the upload incomplete, and read usage at three places.
| Source | Around the part uploads | After the abort |
|---|---|---|
| Volume usage (ONTAP REST `space.used`) | Unchanged at 8,972.9 MiB | Unchanged |
| CloudWatch volume `StorageUsed` | Unchanged | Unchanged |
| Aggregate usage (ONTAP REST `space.block_storage.used`) | Rose by about 1,984 MiB (within a minute of the last part) | Had not dropped within 8.5 minutes |
| CloudWatch file-system SSD `StorageUsed` | Rose by about 1,984 MiB (within a minute of the last part) | Not measured |
After `AbortMultipartUpload`, the aggregate usage did not drop within 8.5 minutes. Later readings were mixed with other writes, so I did not measure when the space returns. The result matches the [AWS compatibility page](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html), which says incomplete parts appear in file-system usage but not in the volume's `StorageUsed`.
## Not checked
- The API used by `s5cmd cp` for the 256 MiB copy on 2026-11-24. I read CloudTrail only for 6 GiB.
- What `rclone check --checksum` returns for an object whose hash can be returned (for example, one uploaded as multipart).
- Whether operations other than `lsf` and `copyto` (large objects, server-side copy) work with `force_path_style = true`.
- Whether the 6 GiB upload failures also occur under conditions other than low free space. I did not confirm that they reproduce.
- When the space held by incomplete parts returns after the abort.
- Results on other configurations (second generation, other throughput capacities).
## Commands used
```sh
aws s3 cp s3://<bucket>/big - | aws s3 cp - s3://<access point alias>/ref --expected-size 6442450944
rclone check <local directory> "ap:<alias>/<prefix>" --include 64m.bin -vv
aws s3api create-multipart-upload --bucket <access point alias> --key <key>
aws s3api abort-multipart-upload --bucket <access point alias> --key <key> --upload-id <upload ID>
```
