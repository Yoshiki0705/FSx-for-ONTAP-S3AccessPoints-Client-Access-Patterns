# The Playbook and the Spokes

🌐 **Language**: [日本語](spoke-relations.md) | **English**

This repository (full name FSx-for-ONTAP-S3AccessPoints-Client-Access-Patterns; Client Access Patterns below) is one Spoke (a separate repository, organized by theme, that uses the Playbook as its entry point). The other Spoke, Serverless-Patterns, is another Spoke of the Playbook, and neither is the source of truth for the other. This repository may link to Serverless-Patterns documents.

## Division of labour

| Where | What it holds |
|---|---|
| [FSx-for-ONTAP-Adoption-Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook) (the Playbook) | The entry point. The core FSx for ONTAP specifications that affect choosing it against other services, S3 Access Points specifications and limits, cross-repository conventions |
| Client Access Patterns (this repository) | Client-tool setup steps, manual checklists, benchmark records, the compatibility matrix |
| [FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns) (Serverless-Patterns) | Serverless processing implementations that follow, operational patterns for the file system |

The Playbook holds specifications and limits, and no Spoke copies them.

## Other Spokes
The reading path into the theme Spokes (the Playbook's VDI validation, analytics, monitoring, cyber resilience, FlexCache, modernization, containers, edge AI and VMware migration) is on the [entry to design, build and operate](workload-entry.en.md). Documents of these Spokes are linked only from that page, and their pins are in the section "入口から参照する Spoke" of [reference pins](reference-pins.md).
## Relationship diagram

```mermaid
flowchart TB
    PB["Playbook<br/>S3 Access Points specifications and limits<br/>core specs that affect selection, conventions"]
    CAP["Client Access Patterns (this repository)<br/>client-tool steps<br/>compatibility matrix, checklists, records"]
    SLP["Serverless-Patterns<br/>serverless processing implementations"]
    CAP -->|"links pinned to a commit SHA"| PB
    SLP -->|"defers specifications and limits"| PB
    CAP -.->|"reports new constraints as Issue / PR drafts"| PB
    CAP -.-|"sibling (links pinned to a release tag)"| SLP
```

The table above and the next section state the same content in prose.

## Flow of information

1. This repository links to Playbook documents with commit-SHA-pinned links, and to Serverless-Patterns documents with release-tag-pinned links. Both values are written in one place, [docs/reference-pins.md](reference-pins.md).
2. When using a client tool here turns up an S3 Access Points constraint, or a specification that affects selection, that the Playbook does not record, the observed fact, steps to reproduce, environment and a successful control are written up as a draft Issue or PR for the Playbook ([procedure](agent/playbook-feedback-flow.md)).
3. The user decides whether to submit a draft. After the Playbook reflects it, this repository moves its pinned commit forward.
4. Findings about the serverless processing implementation go into a draft addressed to Serverless-Patterns.

The contents of this repository can be read from the [README](../README.en.md), and the specifications and limits from the Playbook [constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese).
