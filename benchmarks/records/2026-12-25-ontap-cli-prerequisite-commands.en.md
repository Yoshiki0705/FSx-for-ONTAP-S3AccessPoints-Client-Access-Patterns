# 2026-12-25 Real-hardware check of the ONTAP CLI commands that confirm access point prerequisites

🌐 **Language**: [日本語](2026-12-25-ontap-cli-prerequisite-commands.md) | **English**

> **Class**: Sample measurement. On one file system I ran read-only commands and recorded whether each command was accepted, the shape of its output, and the privilege it needs. No resource was created. The names of the file system, SVMs, node and volumes, and the IP addresses, are hidden.

As a check before creating an access point, I ran the ONTAP CLI commands that the blog and the guides list, in the exact form they give. The primary sources I compared with are the AWS pages [Troubleshooting S3 access point issues](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/troubleshooting-access-points-for-fsxn.html), [Creating access points](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/create-access-points.html), and [Access points restrictions and limitations](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-point-for-fsxn-restrictions-limitations-naming-rules.html) (I read all three in full on 2026-12-25).

## Environment

| Item | Value |
|---|---|
| benchmark_run_id | 20261225-cli |
| Measured on | 2026-12-25 (JST) |
| Region | ap-northeast-1 |
| FSx for ONTAP layout | An existing test file system (first generation `SINGLE_AZ_1`, throughput capacity 128 MBps, SSD 1,024 GiB) with five SVMs |
| ONTAP version | 9.19.1P4D3 in the output of `version` |
| S3 Access Points settings | Nine access points are attached to this file system (`aws fsx describe-s3-access-point-attachments`). None was created or changed this time |
| Client | From my machine, through an EC2 instance already running in the same VPC, a Session Manager port forward to the SSH port of the management endpoint. User `fsxadmin`. The password was read from the Secrets Manager secret tagged with the file system ID and never left my machine |
| Tool and version | OpenSSH client (macOS), ONTAP CLI |
| Object size | Not applicable |
| Parallelism | One session |
| Repetitions and aggregation | Each command once. No aggregation |
| Measurement class | Sample measurement |
| Result | The table below |
| Reproduction | Run the commands in the table below in order as `fsxadmin` |
| Cleanup | Ended the port-forward session and confirmed that none of my Session Manager sessions remained. No resource was created |

## Results

| Command (in the form written) | Privilege | Result |
|---|---|---|
| `version` | admin | Accepted. One line with the ONTAP version |
| `vserver object-store-server show` | admin | Accepted. One SVM with an object store server was listed |
| `vserver show -fields allowed-protocols` | admin | Accepted. All five SVMs included `s3` |
| `vserver show -vserver <SVM> -fields allowed-protocols,disallowed-protocols` | admin | Accepted (the form on the troubleshooting page) |
| `volume show -fields junction-path` | admin | Accepted. A volume with no junction path showed `-` |
| `vserver services name-service ns-switch show -vserver <SVM>` | admin | Accepted. The sources for `passwd` and `group` were listed |
| `vserver services access-check authentication show-creds -node <node> -vserver <SVM> -unix-user-name root -show-partial-unix-creds true` | admin | `Error: "access-check" is not a recognized command` |
| The same | advanced (`set -privilege advanced`) | Accepted. `UNIX UID: root` and `GID: daemon`, in the same form as the success example on the troubleshooting page |

- `show-creds` was accepted only at the advanced privilege level. The troubleshooting page says to run the command as `fsxadmin` but does not give the privilege level (the version I read on 2026-12-25). Enter `set -privilege advanced` before it and `set -privilege admin` afterwards.
- The SVM with an object store server had no access point. The access points are on volumes of the other three SVMs. The Adoption-Playbook constraints note says that an access point cannot be attached on an SVM that has an object store server. This configuration does not contradict that note, but I did not confirm that the attach fails. The restriction is not on the three pages I compared with.

## Not measured

- Attaching an access point to a volume of the SVM that has an object store server (reason: out of scope; that SVM is used in a shared test environment, and I could not confirm beforehand whether creating an access point affects that SVM's ONTAP S3 settings).
- `show-creds` for an SMB user (`-win-name`) (reason: out of scope; the access points in these checks use UNIX users).

## References

- [2026-12-25 record of `rclone sync` deletion, recovery from a full volume, concurrent updates, and copies across separate remotes](2026-12-25-sync-capacity-concurrency-checks.en.md)
- [Specifications compared with observations](../../docs/spec-crosscheck.en.md)
