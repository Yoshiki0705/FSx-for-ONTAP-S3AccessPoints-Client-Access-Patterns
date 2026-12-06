# LucidLink filespace on your own storage: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: The mechanism and pricing terms are confirmed from the official documents (`D`, 2026-12-06). A setup that uses an FSx for ONTAP access point as the store has not been tried (`C`). For the reason below, it does not fit the purpose of collecting data on FSx for ONTAP.

## Overview and target use cases

A LucidLink filespace is a shared drive that mounts on the desktop. Its data is placed in object storage, and on the Enterprise plan that store can be the user's own object storage (Bring your own storage on the pricing page; [Plans and pricing](https://www.lucidlink.com/pricing), read on 2026-12-06). Because an FSx for ONTAP access point can be read and written in S3 form, it looks like a candidate store.

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [Playbook note on S3 Access Points constraints](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese). They are not copied into this page.

## Architecture and flow

A filespace splits data into blocks and places them in object storage, and each client fetches only the blocks it needs ([Access Filespace data through an S3 proxy](https://support.lucidlink.com/hc/en-us/articles/31125540936845-Access-Filespace-data-through-an-S3-proxy-gateway), read on 2026-12-06). The LucidLink Connect FAQ describes regular files as a chunked, client-side encrypted LucidLink layout, and says data cannot be placed directly in the bucket or read directly from it; all access goes through the LucidLink client ([LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ), read on 2026-12-06).

So even if an FSx for ONTAP access point could serve as the store, the volume would hold LucidLink's encrypted blocks, not the original files. NFS and SMB users could not read them as files. Being readable and writable in S3 form and having content that NAS users can use are separate conditions.

## Setup steps

Not filled in. Not written because it has not been tried.

## Verification steps

To try it, the user fills in the [manual checklist](../../../checklists/vendor/lucidlink-filespace/CHECKLIST.en.md) locally. I did not check whether LucidLink accepts an access point alias as its store.

## Known constraints

- The data that goes into the volume is in LucidLink's own format and cannot be used as files over NFS or SMB ("Architecture and flow" above).
- Placing the filespace on your own storage is an Enterprise plan feature (pricing page).

## How to choose

| Item | Content |
|---|---|
| Suited to | Not suited to collecting data on FSx for ONTAP. To use the same data as NAS users from LucidLink, consider [LucidLink Connect](../lucidlink-connect/README.en.md) |
| Constraints | The known constraints above |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

Not filled in.

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| How data is stored | `D` | [LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ), [Access Filespace data through an S3 proxy](https://support.lucidlink.com/hc/en-us/articles/31125540936845-Access-Filespace-data-through-an-S3-proxy-gateway), 2026-12-06 |
| Pricing terms | `D` | [Plans and pricing](https://www.lucidlink.com/pricing), 2026-12-06 |
| Setup steps | `C` | - |
| Verification steps | `C` | - |
