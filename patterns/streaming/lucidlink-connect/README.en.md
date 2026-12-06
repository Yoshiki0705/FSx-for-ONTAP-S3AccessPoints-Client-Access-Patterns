# LucidLink Connect: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: Features and pricing terms are confirmed from the official documents (`D`, 2026-12-06). Behavior with FSx for ONTAP access points has not been tried (`C`). It is an add-on for the Enterprise plan, and trying it needs a contract with LucidLink.

## Overview and target use cases

LucidLink is a filespace that mounts on the desktop as a drive, so that remote editors can open large media without downloading it. LucidLink Connect links objects in existing S3-compatible storage into a filespace without copying them ([LucidLink Connect Overview](https://support.lucidlink.com/hc/en-us/articles/49404760111757-LucidLink-Connect-Overview), read on 2026-12-06). With FSx for ONTAP, the form would be linking volume data produced on the NAS side through an access point and showing it to remote editors. A comparison with other tools is in the [collecting table in the use cases](../../../docs/use-cases.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap).

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [Playbook note on S3 Access Points constraints](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese). They are not copied into this page.

The pricing page ([Plans and pricing](https://www.lucidlink.com/pricing), read on 2026-12-06) shows the following.

| Plan | Shown on the pricing page | LucidLink Connect |
|---|---|---|
| Starter | USD 7 per member per month (100 GB included per member) | Not included |
| Business | USD 27 per member per month (400 GB included per member). 30-day free trial | Not included |
| Enterprise | Custom quote (contact) | Add-on |

The LucidLink Connect FAQ says Connect is purchased as an add-on for the Enterprise plan and asks you to contact your sales representative ([LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ), read on 2026-12-06). Linked files are billed at the negotiated Connect rate.

## Architecture and flow

Connect is configured through the LucidLink API, and once linked, files can be opened from LucidLink clients of version 3.6 or later (FAQ). Linked files stay in the external storage in their original object form, and other applications can use them directly from that storage (FAQ).

## Setup steps

Not filled in. Not written because it has not been tried.

## Verification steps

To try it, the user fills in the [manual checklist](../../../checklists/vendor/lucidlink-connect/CHECKLIST.en.md) locally. Three things to check: whether the access point alias can be registered as external storage, whether linked files open (range reads), and how a file looks after it is updated on the NAS side.

## Known constraints

These constraints are from the LucidLink documentation. They were not checked on FSx for ONTAP.

- Linked files are read-only. A file that is opened and overwritten is stored in the filespace in LucidLink's own format, and the original object does not change (FAQ). Edits do not go back to the volume.
- If the original object changes or is deleted, the link remains but cannot be read until it is recreated (FAQ). It does not suit files that keep being updated on the NAS side.
- Linked files are outside LucidLink's zero-knowledge encryption. LucidLink snapshots hold only the link information, not the data (FAQ). Protect the data on the volume side, for example with FSx for ONTAP snapshots.

## How to choose

| Item | Content |
|---|---|
| Suited to | Showing volume data that rarely changes, such as finished media or archives, to remote editors without copying |
| Constraints | The known constraints above. Whether it works with FSx for ONTAP access points is unconfirmed |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

Not filled in.

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| Features and constraints | `D` | [LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ), 2026-12-06 |
| Pricing terms | `D` | [Plans and pricing](https://www.lucidlink.com/pricing), 2026-12-06 |
| Setup steps | `C` | - |
| Verification steps | `C` | - |
