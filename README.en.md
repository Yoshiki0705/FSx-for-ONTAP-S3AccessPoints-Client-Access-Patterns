# FSx for ONTAP S3 Access Points Client Access Patterns

🌐 **Language**: [日本語](README.md) | **English**

This repository collects information for using Amazon FSx for NetApp ONTAP (FSx for ONTAP) S3 Access Points (the feature that attaches an S3 API entry to a volume) from client tools such as AWS CLI, s5cmd, rclone, and Mountpoint for Amazon S3. It holds confirmation results on real hardware, guidance for choosing a tool, and setup steps.

**Why it exists:** The S3 operations listed in the AWS user guide page [Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html) (the list of S3 operations an access point supports; called "the AWS compatibility list" below) are not the same as the operations a tool sends by default. The documents alone do not tell you which tool fails where. Three examples found on real hardware (one run each):

- `aws s3 cp --no-overwrite`, uploading a local file to an access point, sends a conditional write that must not overwrite an existing key (`If-None-Match: *`). The access point returned `NotImplemented` and the command failed.
- The server-side copy of rclone from a bucket to an access point sends the source object's storage class unchanged in the request to the destination. An object in a general purpose bucket is sent as `STANDARD`, not as `FSX_ONTAP`, the only class the access point accepts, so the copy failed with `InvalidStorageClass`. With `--s3-storage-class FSX_ONTAP` it succeeded. What the client sends was checked against a mock S3 endpoint set up locally, without connecting to AWS ([2026-12-24 record](benchmarks/records/2026-12-24-client-request-check.en.md)).
- Uploads with File Mover Express 1.2.0 (an awslabs tool that sends files from a watched folder to S3) failed with `InvalidStorageClass` whatever storage class the configuration set.

**Who it is for:** You are planning to reach FSx for ONTAP data over the S3 API from scripts or scheduled jobs, and you want to know, before choosing a tool, where its default behavior fails.

**Where to go next:** to choose a tool, read [How to choose](docs/how-to-choose.en.md). To look up what failed for your tool, read the [per-tool results](docs/tool-results.en.md). For setup steps, open the [per-tool guides](patterns/README.en.md).

![Four client tools (on EC2) use the volume over the S3 API through S3 Access Points. A general purpose bucket connects by server-side copy in both directions, and Athena, Bedrock, Lambda, and Transfer Family read over the S3 API](docs/images/s3ap-client-access-overview-en.svg)

Figure 1: How the client tools, S3 Access Points, the volume, the bucket, and the downstream AWS services relate. Of the downstream services in the figure, the Transfer Family SFTP operations were measured in this repository ([record](benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)). Lambda, Athena and Bedrock have [measurement records in other repositories](docs/other-results.en.md).

## Where to start

| What you want to know | Read |
|---|---|
| The entry for VDI, tiered SMB and NFS, performance, cost, data protection and data utilization by design, build and operate phase (including the Playbook and the other Spokes) | [docs/workload-entry.en.md](docs/workload-entry.en.md) |
| How to choose a tool for your use case | [docs/how-to-choose.en.md](docs/how-to-choose.en.md) |
| Confirmation status per tool (the meaning of the levels `M`, `D`, `C` is in the [table below](#confirmation-levels)), and what was checked and what failed | [docs/compatibility-matrix.en.md](docs/compatibility-matrix.en.md), [docs/tool-results.en.md](docs/tool-results.en.md) |
| Setup steps and known failures of one tool | [Per-tool guides](patterns/README.en.md) (a table of the 12 tools) |
| Server-side copy between a bucket and a volume | [docs/server-side-copy.en.md](docs/server-side-copy.en.md) |
| Tool versions and how each tool names an access point; how Mountpoint and S3 Access Points relate | [docs/tool-facts.en.md](docs/tool-facts.en.md), [docs/mountpoint-vs-s3-access-points.en.md](docs/mountpoint-vs-s3-access-points.en.md) |
| Design: the two checks a request through an access point passes (policies, file permissions), and how to choose the network origin (VPC or internet) | [Figure](docs/images/s3ap-access-point-design-en.svg), [`pcuser` overwrite record](benchmarks/records/2026-12-06-overwrite-permission-pcuser.en.md), [choosing the network origin](docs/use-cases.en.md#how-to-choose-between-a-vpc-origin-and-an-internet-origin) |
| Operations: cleaning up incomplete multipart uploads, and the points that break when you run the volume like a bucket (no Lifecycle, SFTP, server-side copy) | [Cleanup steps and script](patterns/ingest/aws-cli/README.en.md), [figure](docs/images/s3ap-operations-limits-en.svg), [2026-12-21 record](benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.en.md) |
| Where this is used, and which AWS services connect | [docs/use-cases.en.md](docs/use-cases.en.md), [docs/integrations-map.en.md](docs/integrations-map.en.md) |
| Results confirmed in other repositories (SMB, 50 GiB, Lambda, Athena and more) | [docs/other-results.en.md](docs/other-results.en.md) |

Indexes for AI agents are [llms.txt](llms.txt) and [AGENTS.md](AGENTS.md) (Japanese).

## What was checked

Everything is one configuration and one run per operation, with no performance figures. Dates are the dates the records were run; the time basis is in each record's environment table.

- 2026-11-24: the four tools AWS CLI, s5cmd, rclone, and Mountpoint for Amazon S3 ([record](benchmarks/records/2026-11-24-client-tools-stage3.en.md))
- 2026-11-27: the reverse direction of server-side copy (volume to bucket), large objects, use alongside NFS, and separate access points ([record](benchmarks/records/2026-11-27-client-tools-additional.en.md))
- 2026-11-30: the API s5cmd uses for a 6 GiB copy, the result of `rclone check`, `force_path_style = true`, and the space used by an incomplete multipart upload ([record](benchmarks/records/2026-11-30-client-tools-followup.en.md))
- 2026-12-05: AWS Transfer Family SFTP operations, and AWS CLI 2.43.2 ([record](benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md))
- 2026-12-06: collecting data onto the volume from s5cmd, rclone, rclone mount, and File Mover Express ([record](benchmarks/records/2026-12-06-client-tools-aggregation.en.md); the File Mover Express 1.2.0 upload failed), a re-check of items not measured before ([record](benchmarks/records/2026-12-06-unmeasured-items-recheck.en.md)), and overwrite and permissions on a `pcuser` access point ([record](benchmarks/records/2026-12-06-overwrite-permission-pcuser.en.md))
- 2026-12-21: a direct rclone copy from Google Cloud Storage to an access point, and a script that cleans up incomplete multipart uploads ([record](benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.en.md))
- 2026-12-24: a check of what the clients send ([record](benchmarks/records/2026-12-24-client-request-check.en.md)). Without connecting to AWS, a mock S3 endpoint set up locally showed only the request headers sent by rclone, AWS CLI, and s5cmd. It does not reproduce FSx for ONTAP's responses, and it is not a record of success or failure.
- 2026-12-25: real-hardware checks of `rclone sync` deletion, recovery from a full volume, concurrent updates, and copies across separate remotes ([record](benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.en.md)). Sample measurements: one configuration, each operation once.
- 2026-12-25: a real-hardware check of the ONTAP CLI commands that confirm access point prerequisites ([record](benchmarks/records/2026-12-25-ontap-cli-prerequisite-commands.en.md)), read-only commands run once each. The specifications that the records and guides rely on, compared with the AWS documentation, are in [Specifications compared with observations](docs/spec-crosscheck.en.md).
- 2026-12-25: attaching an access point on an SVM that has an ONTAP object store server ([record](benchmarks/records/2026-12-25-object-store-server-svm-check.en.md)). On a dedicated SVM, the attach ended in `FAILED` and succeeded after the server was deleted, once each.
- 2027-01-01: re-run of server-side copy with an access point as the source ([record](benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.en.md)). `CopyObject` and `UploadPartCopy` from the access point to a bucket returned `AccessDenied`; reading and the copy from a bucket to the access point succeeded. One configuration, each operation once.

LucidLink was not tried because it needs an Enterprise plan contract; a manual checklist to fill in by hand is in [checklists/vendor](checklists/vendor). Each tool's users, their problems, and what was checked are in the [per-tool results table](docs/tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap). The history of changes is in [CHANGELOG.md](CHANGELOG.md).

## Target tools

| Group | Tools | Directory |
|---|---|---|
| Ingest and transfer | AWS CLI, rclone, s5cmd, AWS Transfer Family, File Mover Express | [patterns/ingest](patterns/ingest) |
| Streaming and mount | Mountpoint for Amazon S3, rclone mount, LucidLink Connect, LucidLink filespace | [patterns/streaming](patterns/streaming) |
| MCP clients | Kiro, Claude Desktop, Microsoft Copilot Studio | [patterns/mcp](patterns/mcp) |

The guides for the 12 tools open one by one from the table in the [per-tool guides](patterns/README.en.md). For commercial tools (File Mover Express and the two LucidLink products), [checklists/vendor](checklists/vendor) holds manual checklists limited to what can be confirmed by hand. Agents do not operate commercial tools.

## Confirmation levels

| Mark | Level | Meaning |
|---|---|---|
| `C` | `candidate` | Unconfirmed (checked neither in official documentation nor on real hardware). No numbers are written |
| `D` | `documented` | Stated in official documentation. Carries a URL and a date |
| `M` | `measured` | Run on real hardware for this repository, with the result (success or failure) recorded. It does not mean success. A failed cell is written `M (failed)`. Carries a link to the record |
| `-` | Not applicable | Put in a column that does not apply to the tool |

In the matrix section "S3 operations used by the tools and the compatibility list", `M` means the tool was confirmed, from the debug log or CloudTrail, to have issued that operation. Whether the operation succeeded is written separately. Details are in [docs/compatibility-matrix.en.md](docs/compatibility-matrix.en.md).

The classes "public case", "official expectation", and "no source" used for the expected uses in [use cases](docs/use-cases.en.md) are separate from the confirmation levels in this table.

## Role of this repository

Specifications and limits for S3 Access Points, and the core FSx for ONTAP specifications that affect how it is chosen against other services, live in the entry-point repository [FSx-for-ONTAP-Adoption-Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook) (the Playbook). This repository is one Spoke (a separate repository, organized by theme, that uses the Playbook as its entry point). It does not copy those specifications; it links to them. The serverless processing that follows is held by the other Spoke, [FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns) (Serverless-Patterns). The division of labour and the relationship among the three repositories are shown with a table and a diagram in [docs/spoke-relations.en.md](docs/spoke-relations.en.md).

Links to the Playbook are pinned to a commit SHA, and links to Serverless-Patterns are pinned to a release tag. The values are written only in [docs/reference-pins.md](docs/reference-pins.md) (Japanese), and `make drift` checks every link against them. For specifications and limits, start with the Playbook [note on S3 Access Points constraints](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese).

## Setting up the development environment and running checks

These steps are for people who change this repository. If you only want to choose a tool, you do not need them. Contribution rules are in [CONTRIBUTING.md](CONTRIBUTING.md), reports of vulnerabilities or leaked secrets in [SECURITY.md](SECURITY.md), and adding a language in [docs/adding-a-language.en.md](docs/adding-a-language.en.md).

1. Run `make install` to install the development dependencies (ruff, pinned).
2. Run `make all` for lint, gates, tests, and the secret scan.
3. Create new patterns from the templates in [docs/templates](docs/templates).
4. Run real benchmarks by hand, only after you have shown the cost estimate and cleanup steps and received approval ([benchmarks/README.en.md](benchmarks/README.en.md)).

## License

MIT. See [LICENSE](LICENSE).
