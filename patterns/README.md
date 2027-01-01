# クライアントツール別の手順書

🌐 **言語**: **日本語** | [English](README.en.md)

ツールごとの README に、設定手順、確認手順、既知の制約、後片付けと戻し方があります。使うツールが決まっていれば、下の表から README を開きます。「状況」の列は、このリポジトリの実機で測ったか、測っていないかを示します。測っていないものには、理由の分類を書いています。どのツールを選ぶかは、[選び方](../docs/how-to-choose.md)にあります。各 README の冒頭の `C`、`D`、`M` は確認水準の記号で、定義は[リポジトリの README の確認水準](../README.md#確認水準)にあります。

| 群 | ツール | 状況 | 手順書 |
|---|---|---|---|
| 取り込み・転送 | AWS CLI | 実機で測定 | [ingest/aws-cli](ingest/aws-cli/README.md) |
| 取り込み・転送 | rclone | 実機で測定 | [ingest/rclone](ingest/rclone/README.md) |
| 取り込み・転送 | s5cmd | 実機で測定 | [ingest/s5cmd](ingest/s5cmd/README.md) |
| 取り込み・転送 | AWS Transfer Family | 実機で測定 | [ingest/aws-transfer-family](ingest/aws-transfer-family/README.md) |
| 取り込み・転送 | File Mover Express | 実機で測定（1.2.0 のアップロードは失敗） | [ingest/file-mover-express](ingest/file-mover-express/README.md) |
| ストリーミング・マウント | Mountpoint for Amazon S3 | 実機で測定 | [streaming/mountpoint-for-amazon-s3](streaming/mountpoint-for-amazon-s3/README.md) |
| ストリーミング・マウント | rclone mount | 実機で測定 | [streaming/rclone-mount](streaming/rclone-mount/README.md) |
| ストリーミング・マウント | LucidLink Connect | 未測定（契約が要るため。理由: 予算）。手動チェックリストあり | [streaming/lucidlink-connect](streaming/lucidlink-connect/README.md) |
| ストリーミング・マウント | LucidLink のファイルスペース | 未測定（契約が要るため。理由: 予算）。手動チェックリストあり | [streaming/lucidlink-filespace](streaming/lucidlink-filespace/README.md) |
| MCP クライアント | Kiro | 未着手（理由: 範囲外）。設定ファイルの場所と書式だけを公式文書で確認 | [mcp/kiro](mcp/kiro/README.md) |
| MCP クライアント | Claude Desktop | 未着手（理由: 範囲外）。設定ファイルの場所と書式だけを公式文書で確認 | [mcp/claude-desktop](mcp/claude-desktop/README.md) |
| MCP クライアント | Microsoft Copilot Studio | 未測定（理由: 時間）。接続方式と認証を公式文書で確認。Copilot への 4 つの経路の比較つき | [mcp/copilot-studio](mcp/copilot-studio/README.md) |
