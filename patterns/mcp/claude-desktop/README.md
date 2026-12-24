# Claude Desktop: MCP クライアントとしての利用

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: 状況は未着手です。FSx for ONTAP の S3 Access Points に接続する MCP サーバを、このリポジトリでは動かしていません（理由: 範囲外。AWS のブログが示す構成は、Amazon Bedrock AgentCore の MCP ゲートウェイの先で AWS Lambda がアクセスポイントを読む形で、実装は Serverless-Patterns にあります）。設定ファイルの場所と書式だけを、公式ドキュメントで確認しています（`D`、2026-12-24）。`D` は公式文書に書かれていること、`C` は実測も文書もないことを指します（[凡例](../../../docs/compatibility-matrix.md)）。 **先に確かめること**: FSx for ONTAP のアクセスポイントを MCP から使う構成が必要なら、AWS のブログが示す構成（Amazon Bedrock AgentCore の MCP ゲートウェイと AWS Lambda。実装は [Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns)）を先に確かめます。このページは、Claude Desktop の設定ファイルの場所と書式だけが必要なときに使います。

## 概要と対象の利用場面

AI クライアントから、ボリュームに集めたファイルを読む場面です。AWS のブログが示す構成は、Amazon Bedrock AgentCore の MCP ゲートウェイの先で AWS Lambda がアクセスポイントを読む形です（[ユースケース](../../../docs/use-cases.md)の表の N3 の行）。手元の AI クライアントで S3 用の MCP サーバを動かす構成は、試していません（理由: 範囲外）。

対象は、手元の Claude Desktop から MCP サーバを呼び出し、S3 Access Points 経由のデータを AI クライアントのツールとして使う場面です。

## 前提

S3 Access Points の前提と上限は、Playbook（FSx-for-ONTAP-Adoption-Playbook。このリポジトリの上位の索引で、S3 Access Points の仕様と上限を持つ）の [S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) を参照してください。

関連: Serverless-Patterns（FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns。Lambda などによる後続のサーバーレス処理の実装を持つ、別のリポジトリ）には、別の MCP クライアント（Amazon Quick Desktop）を使うデモの手順があります。構成は異なるため、Claude Desktop の手順としては読まず、参考として [Serverless-Patterns のデモガイド](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns/blob/v10.0.0-portal-line-icons-and-deps/docs/demo-agentcore-mcp-quick-desktop.md) を参照してください。

## 構成と流れ

未着手です（理由: 範囲外）。S3 Access Points に接続する MCP サーバを動かしていないため、構成と流れは書きません。AWS のブログの構成は、[ユースケース](../../../docs/use-cases.md)の表の N3 の行にあります。

## 設定手順

設定ファイルは `claude_desktop_config.json` です。macOS は `~/Library/Application Support/Claude/claude_desktop_config.json`、Windows は `%APPDATA%\Claude\claude_desktop_config.json`、Linux は `~/.config/Claude/claude_desktop_config.json` にあります。Claude のメニューの Settings、Developer、Edit Config の順に開くと作られます。編集後は Claude Desktop を完全に終了して、起動し直します（[MCP の公式ドキュメント](https://modelcontextprotocol.io/docs/develop/connect-local-servers)、2026-12-24 に閲覧）。

サーバ 1 件の書式の例です（値はプレースホルダ）。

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

MCP の公式ドキュメントは、サーバのパッケージを、版を固定して指定するよう書いています。認証情報は、設定ファイルに直接書かない方針です。`env` に環境変数の参照を書いたときに展開されるかは、公式ドキュメントに書かれていません（2026-12-24 に閲覧）。渡し方は、使う MCP サーバの文書に従います。

## 確認手順

S3 Access Points に接続する MCP サーバでの確認は、未着手です（理由: 範囲外）。設定ファイルの場所と書式だけは、公式ドキュメントの手順で確かめられます。成功するはずの対照として、公式ドキュメントのファイルシステムのサーバ（`@modelcontextprotocol/server-filesystem`）を設定ファイルに書き、Claude Desktop を起動し直します。入力欄の左下の表示から Connectors の管理を開き、`filesystem` が一覧に出れば、設定ファイルの場所と書式は合っています。出ないときは、`mcp.log`（macOS は `~/Library/Logs/Claude`）を見ます。この手順は、公式ドキュメントの記述で、このリポジトリでは実行していません。`filesystem` サーバの `command` と `args` の設定例は、確かめていないため、ここには書きません（理由: 範囲外）。先に、[MCP の公式ドキュメント](https://modelcontextprotocol.io/docs/develop/connect-local-servers)の例を読み、自分の OS の設定ファイルの場所に書けることを確かめてください。

## 既知の制約

未着手です（理由: 範囲外）。S3 Access Points 側の制約は、Playbook にあります。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | 試していない（理由: 範囲外） |
| 制約 | 試していない（理由: 範囲外） |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

設定ファイルに足したサーバの項目を削除します。削除後に Claude Desktop を再起動します。

## 確認水準と出典

| 項目 | 水準 | 出典 |
|---|---|---|
| 設定ファイルの場所と書式 | `D` | https://modelcontextprotocol.io/docs/develop/connect-local-servers（2026-12-24） |
| S3 Access Points に接続する MCP サーバでの動作 | `C` | - |
