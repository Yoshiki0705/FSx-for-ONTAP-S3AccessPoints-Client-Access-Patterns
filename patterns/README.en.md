# Per-tool client access guides

🌐 **Language**: [日本語](README.md) | **English**

Each tool's README has the setup steps, verification steps, known constraints, and cleanup and rollback. If you have already chosen a tool, open its README from the table below. The Status column says whether this repository measured the tool on a real environment; for tools it did not measure, it gives the reason category. To choose a tool, see [How to choose](../docs/how-to-choose.en.md). The `C`, `D` and `M` at the top of each README are confirmation level symbols; they are defined in [Confirmation levels in the repository README](../README.en.md#confirmation-levels).

| Group | Tool | Status | Guide |
|---|---|---|---|
| Ingest and transfer | AWS CLI | Measured on a real environment | [ingest/aws-cli](ingest/aws-cli/README.en.md) |
| Ingest and transfer | rclone | Measured on a real environment | [ingest/rclone](ingest/rclone/README.en.md) |
| Ingest and transfer | s5cmd | Measured on a real environment | [ingest/s5cmd](ingest/s5cmd/README.en.md) |
| Ingest and transfer | AWS Transfer Family | Measured on a real environment | [ingest/aws-transfer-family](ingest/aws-transfer-family/README.en.md) |
| Ingest and transfer | File Mover Express | Measured on a real environment (the 1.2.0 upload failed) | [ingest/file-mover-express](ingest/file-mover-express/README.en.md) |
| Streaming and mount | Mountpoint for Amazon S3 | Measured on a real environment | [streaming/mountpoint-for-amazon-s3](streaming/mountpoint-for-amazon-s3/README.en.md) |
| Streaming and mount | rclone mount | Measured on a real environment | [streaming/rclone-mount](streaming/rclone-mount/README.en.md) |
| Streaming and mount | LucidLink Connect | Not measured (a contract is required; reason: budget). Manual checklist available | [streaming/lucidlink-connect](streaming/lucidlink-connect/README.en.md) |
| Streaming and mount | LucidLink filespace | Not measured (a contract is required; reason: budget). Manual checklist available | [streaming/lucidlink-filespace](streaming/lucidlink-filespace/README.en.md) |
| MCP clients | Kiro | Not started (reason: out of scope). Only the config file location and format are confirmed from official documents | [mcp/kiro](mcp/kiro/README.en.md) |
| MCP clients | Claude Desktop | Not started (reason: out of scope). Only the config file location and format are confirmed from official documents | [mcp/claude-desktop](mcp/claude-desktop/README.en.md) |
| MCP clients | Microsoft Copilot Studio | Not tried (reason: time). Connection methods and authentication confirmed from official documents. Includes a comparison of four routes to Copilot | [mcp/copilot-studio](mcp/copilot-studio/README.en.md) |
