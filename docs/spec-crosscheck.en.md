# Specifications compared with observations

🌐 **Language**: [日本語](spec-crosscheck.md) | **English**

> **Scope of this document**: It compares the specifications that this repository's records and guides rely on with AWS primary sources (user guides, API reference), and states, one row each, whether the real-hardware observations match the documentation. Numbers are not copied; the rows link to the pages. I read each page in full on 2026-12-25.

To use it, find the rows your design relies on, re-read the page in the "Primary source" column, and then decide. The "Match" column compares with results of running each operation once in this configuration (ap-northeast-1, first generation `SINGLE_AZ_1`, throughput capacity 128 MBps, UNIX security style volume).

## Primary sources compared

| Short name | Page |
|---|---|
| Compatibility list | [Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html) |
| Restrictions | [Access points restrictions and limitations](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-point-for-fsxn-restrictions-limitations-naming-rules.html) |
| Creating | [Creating access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/create-access-points.html) |
| Troubleshooting | [Troubleshooting S3 access point issues](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/troubleshooting-access-points-for-fsxn.html) |
| Quotas | [Quotas](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/limits.html) |
| Performance | [Performance](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/performance.html) |
| CopyObject | [CopyObject in the S3 API Reference](https://docs.aws.amazon.com/AmazonS3/latest/API/API_CopyObject.html) |

## Comparison table

| What the documentation says | Primary source | What this Spoke observed | Match |
|---|---|---|---|
| Conditional writes are not supported | Compatibility list | `aws s3 cp --no-overwrite` returned `NotImplemented`: at `PutObject` for 1 MiB and at `CompleteMultipartUpload` for 20 MiB ([2026-11-24](../benchmarks/records/2026-11-24-client-tools-stage3.en.md), [2026-12-25](../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.en.md)) | Matches |
| `FSX_ONTAP` is the only storage class | Compatibility list | rclone's server-side copy from a bucket sent `STANDARD` and got `InvalidStorageClass`; with `FSX_ONTAP` it succeeded ([server-side copy](server-side-copy.en.md)) | Matches |
| The ETag is not an MD5 | Compatibility list | The default `rclone check` could not compare hashes ([2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.en.md)) | Matches |
| Checksums are not stored on the volume and are not returned in responses | Compatibility list | Not measured (reason: out of scope). Contents are compared by hashing over NFS | Not measured |
| Incomplete parts are not in the volume's `StorageUsed` but are in the file system's `StorageUsed` | Compatibility list | The volume's `df` did not change across sending parts ([2026-12-25](../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.en.md)). They showed in the file system's usage ([2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.en.md)) | Matches |
| Incomplete parts are not in volume backups | Compatibility list | Not measured (reason: out of scope) | Not measured |
| Lifecycle is not supported | Compatibility list | Replaced by a script that lists and aborts incomplete uploads ([2026-12-21](../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.en.md)). No Lifecycle configuration request was sent | Not measured |
| `CopyObject` works between buckets and access points, and between access points, within one Region | Compatibility list | Copies from a bucket to an access point succeeded. A copy from an access point to a bucket succeeded on 2026-11-27 and returned `AccessDenied` in the 2027-01-01 re-run ([server-side copy](server-side-copy.en.md), [2027-01-01 record](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.en.md)) | The result for the access-point-as-source direction changed by date |
| A single `CopyObject` has a size limit; larger objects need `UploadPartCopy` | CopyObject | An s5cmd copy over the limit returned `InvalidRequest`; `aws s3 cp` and rclone succeeded with multipart ([2026-11-27](../benchmarks/records/2026-11-27-client-tools-additional.en.md), [2026-11-30](../benchmarks/records/2026-11-30-client-tools-followup.en.md)) | Matches |
| ONTAP has a minimum version | Restrictions | `version` on this file system showed a newer version than the minimum ([2026-12-25 CLI record](../benchmarks/records/2026-12-25-ontap-cli-prerequisite-commands.en.md)) | Matches |
| The volume needs a junction path | Creating, Troubleshooting | `volume show -fields junction-path` shows it; a volume without one shows `-` (2026-12-25 CLI record) | Check method confirmed |
| The SVM must allow the S3 protocol | Troubleshooting | `vserver show -fields allowed-protocols,disallowed-protocols` shows it (2026-12-25 CLI record) | Check method confirmed |
| Use `show-creds` to check that the file system user resolves | Troubleshooting | In the documented form at admin privilege: `"access-check" is not a recognized command`. At advanced privilege it succeeded (2026-12-25 CLI record) | Privilege level not in the documentation |
| When requests exceed the file system's capacity to handle them, you get `503 Slow Down` or `Service Unavailable` | Troubleshooting | With too little free space on the volume, the completion step also returned `ServiceUnavailable`. After freeing space, completing the same upload ID again succeeded, so I judged the cause to be free space, not request volume ([2026-12-25](../benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.en.md)) | Observed in a case the documentation does not describe |
| Using access points lowers the maximum number of volumes per file system | [Quotas](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/limits.html) | Not measured (reason: out of scope). The values and how they differ by HA pair count are in the Quotas row "Maximum number of volumes" | Not measured |
| Network and disk baseline and burst for each throughput capacity | Performance | Performance was not measured (reason: out of scope; every record checks success or failure). The values for this configuration are in the 128 MBps row of the Performance table for first-generation Single-AZ in other Regions | Not measured |
| An access point cannot be attached on an SVM that has an object store server | Not on the six pages above. Stated in the Adoption-Playbook constraints note | On a dedicated SVM: `FAILED` with an object store server (the reason message asks you to delete the existing server), `AVAILABLE` after deleting it. The failure showed in the later state, not in the create response ([2026-12-25 object store server record](../benchmarks/records/2026-12-25-object-store-server-svm-check.en.md)) | Matches (not in the AWS documentation) |

## How the rows that did not match are handled

The two rows "Privilege level not in the documentation" and "Observed in a case the documentation does not describe" do not mean that the AWS documentation is wrong. They mean that real hardware showed a condition the documentation does not state. The guides and the blog now put `set -privilege advanced` before `show-creds`, and say to check both request volume and free space when `ServiceUnavailable` appears.

## How to update

When you add a record, add rows for the specifications it relied on, or update "What this Spoke observed" in existing rows. When you re-read the primary sources on a new date, change the date at the top. The steps are in [docs/agent/primary-sources.md](agent/primary-sources.md).
