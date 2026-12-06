# 2026-12-06 Overwrite and permissions through the `pcuser` access point (real-hardware check)
🌐 **Language**: [日本語](2026-12-06-overwrite-permission-pcuser.md) | **English**
> **Class**: Sample run. One configuration, each operation run once; only success or failure, file inode, owner, and mode were recorded. No performance numbers were recorded. IDs, the account ID, and access point aliases are redacted.

In the 2026-11-27 record ([additional checks](2026-11-27-client-tools-additional.en.md)), the `pcuser` access point overwrote a `root`-owned file (mode 644) in a 777 directory. To find out why, I ran the same overwrite while changing only the directory mode.
## Environment
| Item | Entry |
|---|---|
| benchmark_run_id | 20261204-owr1 |
| Date | 2026-12-06 09:56–10:03 (JST), from creation to removal |
| Region | ap-northeast-1 |
| FSx for ONTAP configuration | The existing test file system (first generation `SINGLE_AZ_1`, throughput capacity 128 MBps, SSD 1,024 GiB). I created a 20 GiB UNIX security style volume for this check only and deleted it at teardown |
| ONTAP version | Not read this time (the ONTAP REST API was not called) |
| S3 Access Points settings | Two on the same volume, both with VPC network origin: one whose file system user is UNIX `root`, one whose file system user is UNIX `pcuser` (UID 65534). No access point policy |
| Client | EC2 t3.large, Amazon Linux 2023, in the same subnet as the file system. The volume was mounted over NFS v4.1 and prepared as `root` |
| Tool and version | AWS CLI (the version bundled in the AMI; only `s3api put-object`) |
| Object size | 19-byte text |
| Concurrency | 1 |
| Repetitions and aggregation | Each operation once; no aggregation |
| Measurement class | Sample run |
| Reproduction | "Procedure" below |
| Cleanup | Deleted both access points, the volume, the EC2 instance, the IAM role and instance profile, and the comparison bucket, and read each back with describe. The tag search still listed the terminated EC2 instance; `describe-instances` showed `terminated` |
## Procedure
1. Mount over NFS as `root` and create two directories: `d777` with mode 777 and `d755` with mode 755. Put a `root`-owned, mode 644 file `f.txt` (content `original`) in each.
2. Reference: write to `d777/f.txt` over NFS as UID 65534.
3. With `aws s3api put-object` through the `pcuser` access point, overwrite `d777/f.txt` and `d755/f.txt`, and create `d777/new.txt` and `d755/new.txt`.
4. Reference: overwrite `d755/f.txt` through the `root` access point.
5. Read `ls -lani` and `stat` over NFS.
## Results
| Operation | Result |
|---|---|
| Write to `d777/f.txt` (`root`-owned, 644) over NFS as UID 65534 (reference) | `Permission denied` |
| Overwrite `d777/f.txt` through the `pcuser` access point | Succeeded. The inode changed from 98 to 102 and the owner from 0 to 65534:65534. Mode 644, new content |
| Overwrite `d755/f.txt` through the `pcuser` access point | `AccessDenied`. The file was unchanged |
| Create `d777/new.txt` through the `pcuser` access point | Succeeded. Owner 65534:65534, mode 644 |
| Create `d755/new.txt` through the `pcuser` access point | `AccessDenied` |
| Overwrite `d755/f.txt` through the `root` access point (reference) | Succeeded. The inode changed from 99 to 103 |
## What the results show
- The same `root`-owned, mode 644 file could be overwritten in `d777` and could not in `d755`. The file mode was the same, so the directory mode made the difference.
- Both overwrites that succeeded (`pcuser` and `root`) changed the inode. The file was re-created and swapped in, not rewritten in place.
- A write by the same UID 65534 to `d777/f.txt` over NFS was refused, so a write that depends only on the file mode does not pass.
- So the overwrite through the `pcuser` access point fits a replacement that the directory's write permission allows. How ONTAP implements this internally was not read in this record.
- One configuration, each operation once. A directory with the sticky bit (`chmod +t`) was tested in [another record](2026-12-06-unmeasured-items-recheck.en.md#overwriting-in-a-directory-with-the-sticky-bit).
## Cleanup result
I read back the two access points, the volume, the IAM role, and the comparison bucket as gone with describe and head calls. The EC2 instance showed `terminated`.
## References
- [2026-11-27 additional checks](2026-11-27-client-tools-additional.en.md)
- [Stage 3 runbook](../stage3-runbook.md)
