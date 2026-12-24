# Claude Desktop: use as an MCP client

🌐 **Language**: [日本語](README.md) | **English**

> **Confirmation level**: Status: not started. This repository has not run an MCP server that reaches FSx for ONTAP S3 Access Points (reason: out of scope; the setup the AWS blog shows has AWS Lambda reading the access point behind the Amazon Bedrock AgentCore MCP gateway, and its implementation is in Serverless-Patterns). Only the config file location and format are confirmed in official documentation (`D`, 2026-12-24). `D` means an official document says so, and `C` means there is neither a measurement nor a document (see the [legend](../../../docs/compatibility-matrix.en.md)). **What to check first**: if you need to use FSx for ONTAP access points from MCP, first check the setup the AWS blog shows (the Amazon Bedrock AgentCore MCP gateway with AWS Lambda; the implementation is in [Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns)). Use this page only when you need the config file location and format for Claude Desktop.

## Overview and target use cases

This covers reading files collected on the volume from an AI client. The setup the AWS blog shows has AWS Lambda reading the access point behind the Amazon Bedrock AgentCore MCP gateway (row N3 of the table in the [use cases](../../../docs/use-cases.en.md)). Running an S3 MCP server in a local AI client has not been tried (reason: out of scope).

The target is calling an MCP server from a local Claude Desktop to use data reached through S3 Access Points as tools in an AI client.

## Prerequisites

For the prerequisites and limits of S3 Access Points, see the [S3 Access Points constraints note](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) (Japanese) in the Playbook (FSx-for-ONTAP-Adoption-Playbook, the parent index of this repository, which holds the S3 Access Points specification and limits).

Related: Serverless-Patterns (FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns, a separate repository that holds implementations of follow-on serverless processing such as Lambda) has a demo for a different MCP client (Amazon Quick Desktop). Its architecture differs, so do not read it as Claude Desktop steps; see the [Serverless-Patterns demo guide](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns/blob/v10.0.0-portal-line-icons-and-deps/docs/en/demo-agentcore-mcp-quick-desktop.md) for reference only.

## Architecture and flow

Not started (reason: out of scope). No MCP server that reaches S3 Access Points has been run, so no architecture or flow is written. The AWS blog's architecture is in row N3 of the table in the [use cases](../../../docs/use-cases.en.md).

## Setup steps

The config file is `claude_desktop_config.json`. On macOS it is `~/Library/Application Support/Claude/claude_desktop_config.json`, on Windows `%APPDATA%\Claude\claude_desktop_config.json`, and on Linux `~/.config/Claude/claude_desktop_config.json`. Open it from the Claude menu: Settings, Developer, Edit Config. After editing, quit Claude Desktop completely and start it again ([MCP official documentation](https://modelcontextprotocol.io/docs/develop/connect-local-servers), read on 2026-12-24).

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

The MCP official documentation says to pin the server package to an exact version. The policy here is not to write credentials directly in the config file. The official documentation does not say whether a reference to an environment variable written in `env` is expanded (read on 2026-12-24). Follow the documentation of the MCP server you use for how to pass them.

## Verification steps

Checking with an MCP server that reaches S3 Access Points has not been started (reason: out of scope). Only the config file location and format can be checked by the steps in the official documentation. As a control that should succeed, write the official documentation's filesystem server (`@modelcontextprotocol/server-filesystem`) into the config file and restart Claude Desktop. Open the Connectors management from the indicator at the lower left of the input box; if `filesystem` appears in the list, the config file location and format are right. If it does not, read `mcp.log` (on macOS, under `~/Library/Logs/Claude`). These steps come from the official documentation and have not been run in this repository. I do not write out the `command` and `args` of the `filesystem` server here because I have not checked them (reason: out of scope). First read the example in the [official MCP documentation](https://modelcontextprotocol.io/docs/develop/connect-local-servers) and check that you can write it into the config file location for your OS.

## Known constraints

Not started (reason: out of scope). The constraints on the S3 Access Points side are in the Playbook.

## How to choose

| Item | Content |
|---|---|
| Suited to | Not tried (reason: out of scope) |
| Constraints | Not tried (reason: out of scope) |
| Other options | [How to choose](../../../docs/how-to-choose.en.md) |

## Cleanup and rollback

Remove the server entry you added to the config file. Restart Claude Desktop after removing it.

## Confirmation level and sources

| Item | Level | Source |
|---|---|---|
| Config file location and format | `D` | https://modelcontextprotocol.io/docs/develop/connect-local-servers (2026-12-24) |
| Behavior with an MCP server that reaches S3 Access Points | `C` | - |
