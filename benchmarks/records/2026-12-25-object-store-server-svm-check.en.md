# 2026-12-25 Real-hardware check of attaching an access point on an SVM that has an ONTAP object store server

🌐 **Language**: [日本語](2026-12-25-object-store-server-svm-check.md) | **English**

> **Class**: Sample measurement. I created an SVM and a volume only for this check, attached an access point to the same volume three times, and recorded the states and messages. Each operation ran once. Performance was not measured. IDs, account IDs, aliases, and IP addresses are hidden.

The Adoption-Playbook constraints note says that attaching an access point fails when the same SVM has an ONTAP object store server. I did not find this restriction in the access point sections of the AWS FSx for ONTAP User Guide (compatibility list, restrictions, creating, troubleshooting; the versions I read in full on 2026-12-25). To check it without changing shared SVMs, I compared, on a dedicated SVM, the state without an object store server (control) and with one.

## Environment

| Item | Value |
|---|---|
| benchmark_run_id | 20261225-objstore |
| Measured on | 2026-12-25 (JST) |
| Region | ap-northeast-1 |
| FSx for ONTAP layout | An existing test file system (first generation `SINGLE_AZ_1`, throughput capacity 128 MBps, IPv4). For this check only, I created one SVM (UNIX security style root volume, not joined to AD) and a 1 GiB UNIX security style volume on it (with a junction path, no storage efficiency), and deleted them at teardown. The file system had five SVMs before, so during the check it was at the SVM limit that [Quotas](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/limits.html) gives for this configuration |
| ONTAP version | 9.19.1P4D3 (`version`) |
| S3 Access Points settings | Internet origin, file system user UNIX `root`, no access point policy. Attached three times to the same volume, one at a time |
| Client | My machine (AWS CLI). The ONTAP CLI ran as `fsxadmin` through a Session Manager port forward via an EC2 instance already running in the same VPC |
| Tool and version | AWS CLI v2, ONTAP CLI |
| Object size | 6 bytes (the control `PutObject`) |
| Parallelism | 1 |
| Repetitions and aggregation | Each operation once. No aggregation |
| Measurement class | Sample measurement |
| Result | The table below |
| Reproduction | Run the steps in the table below in order |
| Cleanup | Deleted the three access points, the volume, and the SVM, and read them back with describe. The file system was back to five SVMs, and no resource with this check's tag remained |

## Results

| Step | Operation | Result |
|---|---|---|
| 1 | On the new SVM, `vserver show -fields allowed-protocols,disallowed-protocols` and `vserver object-store-server show -vserver <SVM>` | `s3` allowed. Object store server: `There are no entries matching your query.` |
| 2 | Control: attach an access point | `AVAILABLE` in 21 seconds. `PutObject` and `ListObjectsV2` succeeded |
| 3 | After 2, the same `show` | `Error: show failed: not authorized for that command` at both admin and advanced privilege |
| 4 | After detaching the access point, the same `show` | `There are no entries matching your query.` |
| 5 | `vserver object-store-server create -vserver <SVM> -object-store-server <FQDN> -is-http-enabled true -is-https-enabled false` | Created (`status-admin` is `up`). A name that is not an FQDN was refused with `A valid object server name must be a fully qualified domain name.` |
| 6 | With 5 in place, attach an access point | The API call succeeded, and 42 seconds later the state was `FAILED`. Reason: `Amazon FSx is unable to create an S3 access point because of an existing ONTAP object storage server on SVM <SVM ID>. Please delete the existing s3 server and retry.` | <!-- allow:naming: verbatim error message -->
| 7 | Detach the failed access point, `vserver object-store-server modify -status-admin down`, then `vserver object-store-server delete` | Deleted. `show` returned `no entries` |
| 8 | Attach an access point again | `AVAILABLE` in 21 seconds. The first `ListObjectsV2` right after returned `ServiceUnavailable` (reached max retries: 2); a retry about one minute later succeeded |

- On an SVM with an object store server, attaching an access point ended in `FAILED`. The reason message asks you to delete the existing object store server and retry. After I deleted it, the same volume accepted an access point. This matches the Adoption-Playbook constraints note.
- The failure showed in the later state (`Lifecycle` and `LifecycleTransitionReason`), not in the response to `create-and-attach-s3-access-point`. Do not take the create response alone as success.
- With an access point attached, `vserver object-store-server show` for that SVM returned `not authorized for that command`, and after detaching it returned `no entries` again. I think FSx for ONTAP creates an object store server on that SVM that `fsxadmin` cannot see (I did not check ONTAP internals). It follows that an SVM listed by `vserver object-store-server show` without an SVM filter has an object store server that a user created, and cannot take an access point.
- The `ServiceUnavailable` right after step 8 was observed once. In the control in step 2, the request right after `AVAILABLE` succeeded. If a request fails right after `AVAILABLE`, wait and retry.

## Not measured

- An object store server with HTTPS, an SVM joined to AD, and second- or third-generation file systems (reason: out of scope).
- Creating an object store server on an SVM that already has an access point (reason: out of scope; it would create the same kind of resource as the managed object store server, and I could not check the effect on the existing access point beforehand).

## References

- [2026-12-25 record of the ONTAP CLI prerequisite commands](2026-12-25-ontap-cli-prerequisite-commands.en.md)
- [Specifications compared with observations](../../docs/spec-crosscheck.en.md)
