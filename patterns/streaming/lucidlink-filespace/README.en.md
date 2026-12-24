# LucidLink filespace on your own storage: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: The mechanism and contract terms are confirmed from the official documents (`D`, 2026-12-06). A setup that uses an FSx for ONTAP access point as the store has not been tried (`C`). `D` means an official document says so, and `C` means there is neither a measurement nor a document (see the [legend](../../../docs/compatibility-matrix.en.md)). I did not try it because placing the filespace on your own storage is an Enterprise plan feature and needs a contract with LucidLink (reason: budget). According to the LucidLink FAQ, the data is stored in LucidLink's own format, so it reads as not suited to using the volume's files over NFS or SMB. The steps a reader with a contract can run locally are under "Verification steps".

## Overview and target use cases

A LucidLink filespace is a shared drive that mounts on the desktop. Its data is placed in object storage, and on the Enterprise plan that store can be the user's own object storage (Bring your own storage on the pricing page; [Plans and pricing](https://www.lucidlink.com/pricing), read on 2026-12-06). Because an FSx for ONTAP access point can be read and written in S3 form, it looks usable as the store.

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [S3 Access Points constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) in the Playbook (FSx-for-ONTAP-Adoption-Playbook, the parent index of this repository, which holds the S3 Access Points specification and limits). They are not copied into this page.

## Architecture and flow

A filespace splits data into blocks and places them in object storage, and each client fetches only the blocks it needs ([Access Filespace data through an S3 proxy](https://support.lucidlink.com/hc/en-us/articles/31125540936845-Access-Filespace-data-through-an-S3-proxy-gateway), read on 2026-12-06). The LucidLink Connect FAQ describes regular files as a chunked, client-side encrypted LucidLink layout, and says data cannot be placed directly in the bucket or read directly from it; all access goes through the LucidLink client ([LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ), read on 2026-12-06).

So even if an FSx for ONTAP access point could serve as the store, the volume would hold LucidLink's encrypted blocks, not the original files. NFS and SMB users could not read them as files. Being readable and writable in S3 form and having content that NAS users can use are separate conditions.

## Setup steps

Not done (reason: budget; it needs an Enterprise plan contract).

## Verification steps

These are steps for a reader with a contract to run in their own environment. They follow the LucidLink Classic Help Center page "Initialize Other Cloud Filespace" (read on 2026-12-24); I have not checked that they match the current screens, and they have not been run in this repository. Write the results in the [manual checklist](../../../checklists/vendor/lucidlink-filespace/CHECKLIST.en.md).

1. Control (confirm that reads and writes to the same storage succeed without LucidLink): with the access key you will register, run `aws s3api put-object --bucket <alias> --key lucidlink-check/a.txt --body a.txt` and `aws s3api get-object --bucket <alias> --key lucidlink-check/a.txt b.txt`. Both succeeding, with `a.txt` and `b.txt` having the same content, is the pass condition.
2. Registration: when creating the filespace, choose Other Cloud, enter the endpoint URL, the bucket name (the access point alias) and the region, and initialize it. The pass condition is that initialization completes. If it fails, record the full error. Access points accept only virtual-hosted-style addressing.
3. What the volume holds: if step 2 succeeds, write one file into the filespace, mount the volume over NFS or SMB, and look at what was placed there. If the FAQ is right, the original file is not visible and only LucidLink blocks are present. The pass condition is to record, as is, what you saw and whether it opened as the original file.

## Known constraints

- The data that goes into the volume is in LucidLink's own format and cannot be used as files over NFS or SMB ("Architecture and flow" above).
- Placing the filespace on your own storage is an Enterprise plan feature (pricing page).

## How to choose

| Item | Content |
|---|---|
| Suited to | It reads as not suited to collecting data on FSx for ONTAP. To use the same data as NAS users from LucidLink, consider [LucidLink Connect](../lucidlink-connect/README.en.md) |
| Constraints | The known constraints above. Whether an FSx for ONTAP access point can be the store has not been tried (reason: budget) |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

After the verification steps, delete the filespace you made for the check on the LucidLink side, and delete the objects under `lucidlink-check/` on the access point with `aws s3api delete-object`. Disable and delete the access key you made for the check on the AWS side.

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| How data is stored | `D` | [LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ), [Access Filespace data through an S3 proxy](https://support.lucidlink.com/hc/en-us/articles/31125540936845-Access-Filespace-data-through-an-S3-proxy-gateway), 2026-12-06 |
| Contract terms | `D` | [Plans and pricing](https://www.lucidlink.com/pricing), 2026-12-06 |
| Setup steps | `C` | - |
| Verification steps | `C` | - |
