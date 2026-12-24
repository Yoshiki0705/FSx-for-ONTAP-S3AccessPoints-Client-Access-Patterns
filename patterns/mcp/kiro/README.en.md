# Kiro: use as an MCP client

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: Status: not started. This repository has not run an MCP server that reaches FSx for ONTAP S3 Access Points (reason: out of scope; the setup the AWS blog shows has AWS Lambda reading the access point behind the Amazon Bedrock AgentCore MCP gateway, and its implementation is in Serverless-Patterns). Only the config file location and format are confirmed in official documentation (`D`, 2026-12-24). `D` means an official document says so, and `C` means there is neither a measurement nor a document (see the [legend](../../../docs/compatibility-matrix.en.md)). **What to check first**: if you need to use FSx for ONTAP access points from MCP, first check the setup the AWS blog shows (the Amazon Bedrock AgentCore MCP gateway with AWS Lambda; the implementation is in [Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns)). Use this page only when you need the config file location and format for Kiro.

## Overview and target use cases

This covers reading files collected on the volume from an AI client. The setup the AWS blog shows has AWS Lambda reading the access point behind the Amazon Bedrock AgentCore MCP gateway (row N3 of the table in the [use cases](../../../docs/use-cases.en.md)). Running an S3 MCP server in a local AI client has not been tried (reason: out of scope).

The target is calling an MCP server from Kiro to use data reached through S3 Access Points as tools in an AI client.

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [S3 Access Points constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) in the Playbook (FSx-for-ONTAP-Adoption-Playbook, the parent index of this repository, which holds the S3 Access Points specification and limits).

## Architecture and flow

Not started (reason: out of scope). No MCP server that reaches S3 Access Points has been run, so no architecture or flow is written. The AWS blog's architecture is in row N3 of the table in the [use cases](../../../docs/use-cases.en.md).

## Setup steps

The config files are the workspace-level `.kiro/settings/mcp.json` and the user-level `~/.kiro/settings/mcp.json`. When both exist they are merged. For a server with the same name, the order of priority is the agent configuration's `mcpServers`, then the workspace, then the user. Saving the file reloads it ([Kiro official documentation](https://kiro.dev/docs/mcp/configuration/), read on 2026-12-24).

Format for one server (values are placeholders):

```json
{
  "mcpServers": {
    "<server-name>": {
      "command": "<command-that-starts-the-server>",
      "args": ["<argument>"],
      "env": { "<NAME>": "<value-or-reference>" }
    }
  }
}
```

Do not write credentials directly in the config file; refer to environment variables in the form `${NAME}`. Kiro expands only approved environment variables. Add the variables you use under "Mcp Approved Env Vars" in Kiro's settings to approve them (Kiro official documentation).

## Verification steps

Checking with an MCP server that reaches S3 Access Points has not been started (reason: out of scope). Only the config file format can be checked locally. As a control that should succeed, write one server with `disabled` set to `false` into the workspace `.kiro/settings/mcp.json`, save it, and see whether Kiro reloads and shows that server as connected. The Kiro documentation says saving reloads the file. These steps come from the official documentation and have not been run in this repository. I do not write out the `command` and `args` of the one server to add because I have not checked them (reason: out of scope). First pick a server to connect from the examples in the [official Kiro documentation](https://kiro.dev/docs/mcp/configuration/), and check that the command needed to start it is on your machine.

## Known constraints

Not started (reason: out of scope). The constraints on the S3 Access Points side are in the Playbook.

## How to choose

| Item | Content |
|---|---|
| Suited to | Not tried (reason: out of scope) |
| Constraints | Not tried (reason: out of scope) |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

Remove the server entry you added to the config file. You can also disable it by setting `disabled` to `true`.

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| Config file location and format | `D` | https://kiro.dev/docs/mcp/configuration/ (2026-12-24) |
| Behavior with an MCP server that reaches S3 Access Points | `C` | - |
