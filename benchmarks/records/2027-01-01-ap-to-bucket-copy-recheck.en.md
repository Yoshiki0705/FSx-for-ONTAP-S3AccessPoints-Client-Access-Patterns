# 2027-01-01 Re-run of server-side copy with an access point as the source
🌐 **Language**: [日本語](2027-01-01-ap-to-bucket-copy-recheck.md) | **English**
> **Level**: Sample measurement. Each operation ran once, and no performance was measured. IDs, account IDs and aliases are masked.
The 2026-11-27 record shows copies with an access point as the source and a general purpose bucket as the destination succeeding. The Adoption-Playbook records that the same direction returned `403 AccessDenied` in all nine conditions on 2026-12-21 ([note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/access-point-to-bucket-copy-denied.md), Japanese). This run did not look into why the result changed with the date. It only checks the current state by running the same direction once per operation.
## Environment
| Item | Entry |
|---|---|
| benchmark_run_id | 20270101-apcopy-recheck |
| Measured on | 2027-01-01 01:53 to 01:54 (Japan time; 2026-12-31 16:53 to 16:54 UTC) |
| Region | ap-northeast-1 |
| FSx for ONTAP configuration | An existing test file system (first generation `SINGLE_AZ_1`, throughput capacity 128 MBps). An access point on a UNIX security style volume (internet origin, UNIX `root` file system user, no access point policy) |
| Destination | A general purpose bucket created for this check (same Region, same account), deleted afterwards |
| Client | A local terminal, AWS CLI 2.38.3, an IAM Identity Center administrator role |
| Object size | 64 MiB (random; first 16 hex digits of SHA-256 `6d22803764b6f15d`) |
| Parallelism | 1 |
| Repetitions and aggregation | Each operation once. No aggregation |
| Measurement class | Sample measurement |
| Cleanup | The bucket was deleted, and the check prefix on the access point was read back with 0 objects |
## Results
| Order | Operation | Result |
|---|---|---|
| 1 | Write the 64 MiB object to the access point with `aws s3 cp` | Succeeded |
| 2 | `aws s3api get-object` (read from the access point) | Succeeded; 67,108,864 bytes |
| 3 | `aws s3api copy-object` (access point to bucket) | `AccessDenied` |
| 4 | `aws s3 cp s3://<access point>/<key> s3://<bucket>/<key>` (`UploadPartCopy`) | `AccessDenied` (on the `UploadPartCopy` call) |
| 5 | Control: `copy-object` from the bucket to the access point | Succeeded; the ETag ends in `-1` |
- The 403 that the Playbook recorded on 2026-12-21 reproduced in the same direction on 2027-01-01. Reading (2) and the copy from a bucket to the access point (5) succeeded; only `CopyObject` and `UploadPartCopy` with the access point as the source failed.
- The 2026-11-27 success does not reproduce in this environment now. This record does not show why the result changed with the date.
- Reading then writing (`GetObject` then `PutObject`) was not tried here. The Playbook note records that this route worked.
## Not measured
- The cause of the 403, and when it returns to normal (reason: out of scope; only observations are recorded).
- Copies over 5 GiB, VPC-origin access points, Windows file system users, other accounts and Regions (reason: out of scope).
- How often to re-check. Try one before you rely on it again.
## References
- [Server-side copy and client tools](../../docs/server-side-copy.en.md)
- [2026-11-27 additional checks](2026-11-27-client-tools-additional.en.md)
