# FSx for ONTAP S3 Access Points Client Access Patterns

🌐 **Language**: [日本語](README.md) | **English**

This repository collects confirmation results on real hardware, selection guidance, and setup steps for using Amazon FSx for NetApp ONTAP (FSx for ONTAP) S3 Access Points (the feature that attaches an S3 API entry to a volume) from client tools such as AWS CLI, s5cmd, rclone, and Mountpoint for Amazon S3 (called "client access" below).

**Why it exists:** The S3 operations in AWS's compatibility list are not the same as the operations a tool sends by default, and the documents alone do not tell you which tool fails where. For example, `aws s3 cp --no-overwrite` fails because it sends a conditional write, and the server-side copy of rclone fails because it sends `STANDARD` as the storage class. The results here come from trying the tools on real hardware, so that you can learn about such failures before you choose a tool.

**Who it is for:** You are planning to reach FSx for ONTAP data over the S3 API from scripts or scheduled jobs, and you want to know, before choosing a tool, where its default behavior fails.

> **Current status**: Real-hardware checks in one configuration, one run per operation. The four tools (AWS CLI, s5cmd, rclone, Mountpoint for Amazon S3) were checked on 2026-11-24. On 2026-11-27 the reverse direction of server-side copy, large objects, use alongside NFS, and separate access points were checked ([record](benchmarks/records/2026-11-24-client-tools-stage3.en.md), [additional record](benchmarks/records/2026-11-27-client-tools-additional.en.md)). There are no performance figures. On 2026-12-06, collecting data onto the volume from s5cmd, rclone, rclone mount, and File Mover Express was checked ([collecting record](benchmarks/records/2026-12-06-client-tools-aggregation.en.md)). Uploads with File Mover Express 1.2.0 failed. LucidLink was not tried because it needs an Enterprise plan contract; a manual checklist exists to be filled in by hand. Each tool's users, their problems, and what was checked are in the [collecting table in the use cases](docs/use-cases.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap).

![Four client tools on Amazon EC2 use an Amazon FSx for NetApp ONTAP volume over the S3 API through S3 Access Points, connect to an Amazon S3 general purpose bucket by server-side copy (measured in both directions, bucket and volume), and Amazon Athena, Amazon Bedrock, AWS Lambda, and AWS Transfer Family read over the S3 API](docs/images/s3ap-client-access-overview-en.svg)

Figure 1: How the client tools, S3 Access Points, the volume, the bucket, and the downstream AWS services relate. Of the services at the lower right, the Transfer Family SFTP operations were measured in this repository ([record](benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.en.md)). Lambda, Athena and Bedrock have [measurement records in other repositories](docs/other-results.en.md).

## Where to start

| What you want to know | Read |
|---|---|
| Where this is used (on-premises ONTAP, new and existing FSx for ONTAP users) | [docs/use-cases.en.md](docs/use-cases.en.md) |
| Which AWS services and products connect, and which client tools are involved | [docs/integrations-map.en.md](docs/integrations-map.en.md) |
| Confirmation status per tool | [docs/compatibility-matrix.en.md](docs/compatibility-matrix.en.md) |
| Results confirmed in other repositories (SMB, 50 GiB, Lambda, Athena and more) | [docs/other-results.en.md](docs/other-results.en.md) |
| How to choose from use case and requirements | [docs/how-to-choose.en.md](docs/how-to-choose.en.md) |
| Server-side copy between a bucket and a volume | [docs/server-side-copy.en.md](docs/server-side-copy.en.md) |

Indexes for AI agents are [llms.txt](llms.txt) and [AGENTS.md](AGENTS.md).

## Role of this repository

Specifications and limits for S3 Access Points, and the core FSx for ONTAP specifications that affect how it is chosen against other services, live in the entry-point repository [FSx-for-ONTAP-Adoption-Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook) (the Playbook). This repository is one Spoke under the Playbook. It does not copy those specifications; it links to them. The Spoke holds client-tool setup steps, checklists, and measurement records. The serverless processing that follows is held by a sibling Spoke, [FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns).

| Where | What it holds |
|---|---|
| Playbook | S3 Access Points specifications and limits, the core FSx for ONTAP specifications that affect choosing it against other services, cross-repository conventions |
| Spoke (this repository) | Client-tool setup steps, manual checklists, benchmark records, the compatibility matrix |
| Sibling Spoke (Serverless-Patterns) | Serverless processing implementations, operational patterns for the file system |

The relationship among the three repositories is shown in [docs/spoke-relations.en.md](docs/spoke-relations.en.md).

## Pinned references

Links to the Playbook are pinned to a commit SHA, and links to Serverless-Patterns are pinned to a release tag. The values are written only in [docs/reference-pins.md](docs/reference-pins.md), and `make drift` checks every link against them. For specifications and limits, start with the Playbook [note on S3 Access Points constraints](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese).

## Target tools

| Group | Tools | Directory |
|---|---|---|
| Ingest and transfer | AWS CLI, rclone, s5cmd, AWS Transfer Family, File Mover Express | [patterns/ingest](patterns/ingest) |
| Streaming and mount | Mountpoint for Amazon S3, rclone mount, LucidLink Connect, LucidLink filespace | [patterns/streaming](patterns/streaming) |
| MCP clients | Kiro, Claude Desktop | [patterns/mcp](patterns/mcp) |

For commercial tools (File Mover Express and the two LucidLink products), [checklists/vendor](checklists/vendor) holds manual checklists limited to what can be confirmed by hand. Agents do not operate commercial tools.

## Confirmation levels

| Mark | Level | Meaning |
|---|---|---|
| `C` | `candidate` | Unconfirmed. No numbers are written |
| `D` | `documented` | Stated in official documentation. Carries a URL and a date |
| `M` | `measured` | Run and confirmed by hand. Carries a link to the record |

Details are in [docs/compatibility-matrix.en.md](docs/compatibility-matrix.en.md).

## Where to start choosing

[docs/how-to-choose.en.md](docs/how-to-choose.en.md) selects by use case and requirements. Every option has constraints, and the table lists them in the same format for each.

## Getting started

1. Run `make install` to install the development dependencies (ruff, pinned).
2. Run `make all` for lint, gates, tests, and the secret scan.
3. Create new patterns from the templates in [docs/templates](docs/templates).
4. Run real benchmarks by hand, only after you have shown the cost estimate and cleanup steps and received approval ([benchmarks/README.en.md](benchmarks/README.en.md)).

## Adding a language

README files exist in Japanese and English. Steps for adding another are in [docs/adding-a-language.en.md](docs/adding-a-language.en.md).

## License

MIT. See [LICENSE](LICENSE).
