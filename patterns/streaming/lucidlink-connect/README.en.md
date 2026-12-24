# LucidLink Connect: client access pattern

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: Features and contract terms are confirmed from the official documents (`D`, 2026-12-24). Behavior with FSx for ONTAP access points has not been tried (`C`). `D` means an official document says so, and `C` means there is neither a measurement nor a document (see the [legend](../../../docs/compatibility-matrix.en.md)). I did not try it because Connect is an add-on for the Enterprise plan and needs a contract with LucidLink (reason: budget). The steps a reader with a contract can run locally are under "Verification steps".

## Overview and target use cases

LucidLink is a filespace that mounts on the desktop as a drive, so that remote editors can open large media without downloading it. LucidLink Connect links objects in existing S3-compatible storage into a filespace without copying them ([LucidLink Connect Overview](https://support.lucidlink.com/hc/en-us/articles/49404760111757-LucidLink-Connect-Overview), read on 2026-12-24). With FSx for ONTAP, the form would be linking volume data produced on the NAS side through an access point and showing it to remote editors. A comparison with other tools is in the [per-tool results table](../../../docs/tool-results.en.md#client-tool-users-and-collecting-data-on-fsx-for-ontap).

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [S3 Access Points constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) in the Playbook (FSx-for-ONTAP-Adoption-Playbook, the parent index of this repository, which holds the S3 Access Points specification and limits). They are not copied into this page.

The LucidLink-side prerequisites, according to the Overview, are as follows. The person operating must be a workspace Owner or Admin, or a filespace admin. The filespace format must be 3.6 or newer. The storage needs an endpoint that starts with `https://` and a read-only access key that allows only `s3:GetObject` (plus `s3:ListBucket` to browse).

The scope of permissions for the read-only access key is not confirmed from the full LucidLink documentation. When I tried to recheck it, the Overview page returned HTTP 403 and could not be opened. The `s3:GetObject` and `s3:ListBucket` above come from the Overview text I read earlier. I have not checked whether LucidLink requires any other permission.

On the AWS side, create this key under a dedicated IAM user and limit its permissions to the access point. In the form shown in the AWS documentation ([IAM policies for access points](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-points-policies.html), read on 2026-12-24), it looks like this. No record registers this example in LucidLink (reason: budget).

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:<region>:<account-id>:accesspoint/<access-point-name>"
    },
    {
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:<region>:<account-id>:accesspoint/<access-point-name>/object/*"
    }
  ]
}
```


On the contract, the LucidLink Connect FAQ says Connect is purchased as an add-on for the Enterprise plan and asks you to contact your sales representative ([LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ), read on 2026-12-06). For prices, see the [pricing page](https://www.lucidlink.com/pricing). On 2026-12-06 the pricing page did not include Connect in the Starter and Business plans.

## Architecture and flow

In Connect, you add a data store (the storage to connect to) on the LucidLink Connect screen of the LucidLink app, then choose files and link them (Overview). Once linked, the files can be opened from LucidLink clients (FAQ). Linked files stay in the external storage in their original object form, and other applications can use them directly from that storage (FAQ).

## Setup steps

Not done (reason: budget; it needs an Enterprise plan contract). The setup values for an FSx for ONTAP access point are to be confirmed with your own contract in step 2 of the "Verification steps" below.

## Verification steps

These are steps for a reader with a contract to run in their own environment. They follow the screen items in the Overview and have not been run in this repository. Write the results in the [manual checklist](../../../checklists/vendor/lucidlink-connect/CHECKLIST.en.md).

1. Control (confirm that the same read succeeds without LucidLink): with the access key you will register, run `aws s3api list-objects-v2 --bucket <alias> --max-keys 1` and `aws s3api get-object --bucket <alias> --key <key> --range bytes=0-99 part.bin`. Both succeeding is the pass condition. If one fails, fix the IAM permissions, the access point policy and network origin, and the spelling of the alias before going to LucidLink.
2. Registration: on the LucidLink Connect screen, use Add data store to add an S3 data store. Enter the access point alias as the bucket name. Check which of Provider Amazon AWS and Other is accepted. With Other, enter an `https://` S3 endpoint as the endpoint. Access points accept only virtual-hosted-style addressing, so turn on Use virtual-hosted-style addressing under Advanced settings. The pass condition is that the files in the bucket appear in the list after the data store is created. According to the Overview, a wrong key or an unreachable endpoint shows `Can't reach`.
3. Range reads: pick one large file (such as a video) from the list and link it into the filespace with Connect files. Open it in the LucidLink desktop client and seek to a position in the middle. The pass condition is that it can be read from the middle before the whole file is downloaded.
4. How an update looks: mount the volume over NFS or SMB and rewrite the linked file under the same name. Then open the same file in the LucidLink client. If the FAQ is right, it can no longer be read and the link has to be recreated. The pass condition is to record, as is, whether it opened or not and the text of any error.

## Known constraints

These constraints are from the LucidLink documentation. They were not checked on FSx for ONTAP.

- Linked files are read-only. A file that is opened and overwritten is stored in the filespace in LucidLink's own format, and the original object does not change (FAQ). Edits do not go back to the volume.
- If the original object changes or is deleted, the link remains but cannot be read until it is recreated (FAQ). It does not suit files that keep being updated on the NAS side.
- Linked files are outside LucidLink's zero-knowledge encryption. LucidLink snapshots hold only the link information, not the data (FAQ). Protect the data on the volume side, for example with FSx for ONTAP snapshots.
- The URLs that LucidLink generates to access the data are valid for 7 days by default, and LucidLink renews them automatically. URLs inside a snapshot are not renewed, so after they expire the files can no longer be opened from the snapshot (Overview).

## How to choose

| Item | Content |
|---|---|
| Suited to | Showing volume data that rarely changes, such as finished media or archives, to remote editors without copying |
| Constraints | The known constraints above. Whether it works with FSx for ONTAP access points has not been tried (reason: budget) |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

After the verification steps, delete the data store you made for the check on the LucidLink Connect screen (Delete data store). According to the Overview, the links made from that data store are removed from LucidLink and the files in the storage are not deleted. Disable and delete the read-only access key you made for the check on the AWS side, and delete the dedicated IAM user too.

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| Features and constraints | `D` | [LucidLink Connect Overview](https://support.lucidlink.com/hc/en-us/articles/49404760111757-LucidLink-Connect-Overview) (2026-12-24), [LucidLink Connect FAQ](https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ) (2026-12-06) |
| Contract terms | `D` | [Plans and pricing](https://www.lucidlink.com/pricing), 2026-12-06 |
| Setup steps | `C` | - |
| Verification steps | `C` | - |
