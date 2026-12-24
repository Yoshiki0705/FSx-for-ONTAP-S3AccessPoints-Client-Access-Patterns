# Kiro: MCP クライアントとしての利用

🌐 **言語**: **日本語** | [English](README.en.md)

> **確認水準**: 状況は未着手です。FSx for ONTAP の S3 Access Points に接続する MCP サーバを、このリポジトリでは動かしていません（理由: 範囲外。AWS のブログが示す構成は、Amazon Bedrock AgentCore の MCP ゲートウェイの先で AWS Lambda がアクセスポイントを読む形で、実装は Serverless-Patterns にあります）。設定ファイルの場所と書式だけを、公式ドキュメントで確認しています（`D`、2026-12-24）。`D` は公式文書に書かれていること、`C` は実測も文書もないことを指します（[凡例](../../../docs/compatibility-matrix.md)）。 **先に確かめること**: FSx for ONTAP のアクセスポイントを MCP から使う構成が必要なら、AWS のブログが示す構成（Amazon Bedrock AgentCore の MCP ゲートウェイと AWS Lambda。実装は [Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns)）を先に確かめます。このページは、Kiro の設定ファイルの場所と書式だけが必要なときに使います。

## 概要と対象の利用場面

AI クライアントから、ボリュームに集めたファイルを読む場面です。AWS のブログが示す構成は、Amazon Bedrock AgentCore の MCP ゲートウェイの先で AWS Lambda がアクセスポイントを読む形です（[ユースケース](../../../docs/use-cases.md)の表の N3 の行）。手元の AI クライアントで S3 用の MCP サーバを動かす構成は、試していません（理由: 範囲外）。

対象は、Kiro から MCP サーバを呼び出し、S3 Access Points 経由のデータを AI クライアントのツールとして使う場面です。

## 前提

S3 Access Points の前提と上限は、Playbook（FSx-for-ONTAP-Adoption-Playbook。このリポジトリの上位の索引で、S3 Access Points の仕様と上限を持つ）の [S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/dde6b44aa97b139f06251634f845c98c12896a87/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) を参照してください。

## 構成と流れ

未着手です（理由: 範囲外）。S3 Access Points に接続する MCP サーバを動かしていないため、構成と流れは書きません。AWS のブログの構成は、[ユースケース](../../../docs/use-cases.md)の表の N3 の行にあります。

## 設定手順

設定ファイルは、ワークスペース単位の `.kiro/settings/mcp.json` と、ユーザー単位の `~/.kiro/settings/mcp.json` です。両方あれば合成されます。同じ名前のサーバがあれば、エージェントの設定の `mcpServers`、ワークスペース、ユーザーの順に優先されます。保存すると再読み込みされます（[Kiro の公式ドキュメント](https://kiro.dev/docs/mcp/configuration/)、2026-12-24 に閲覧）。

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

認証情報は、設定ファイルに直接書かず、`${NAME}` の形で環境変数を参照します。Kiro は、承認した環境変数だけを展開します。Kiro の設定の「Mcp Approved Env Vars」に、使う変数を追加して承認します（Kiro の公式ドキュメント）。

## 確認手順

S3 Access Points に接続する MCP サーバでの確認は、未着手です（理由: 範囲外）。設定ファイルの書式だけは、手元で確かめられます。成功するはずの対照として、ワークスペースの `.kiro/settings/mcp.json` に、`disabled` を `false` にしたサーバを 1 件書いて保存し、Kiro が再読み込みして、そのサーバを接続済みとして表示するかを見ます。Kiro の文書は、保存すると再読み込みされると書いています。この手順は、公式ドキュメントの記述で、このリポジトリでは実行していません。書き込むサーバ 1 件の `command` と `args` の設定例は、確かめていないため、ここには書きません（理由: 範囲外）。先に、[Kiro の公式ドキュメント](https://kiro.dev/docs/mcp/configuration/)の例から接続を確かめるサーバを選び、その起動に必要なコマンドが手元にあることを確かめてください。

## 既知の制約

未着手です（理由: 範囲外）。S3 Access Points 側の制約は、Playbook にあります。

## 選び方

| 項目 | 内容 |
|---|---|
| 向く場面 | 試していない（理由: 範囲外） |
| 制約 | 試していない（理由: 範囲外） |
| 他の選択肢 | [選び方](../../../docs/how-to-choose.md) |

## 後片付けと戻し方

設定ファイルに足したサーバの項目を削除します。`disabled` を `true` にしても無効にできます。

## 確認水準と出典

| 項目 | 水準 | 出典 |
|---|---|---|
| 設定ファイルの場所と書式 | `D` | https://kiro.dev/docs/mcp/configuration/（2026-12-24） |
| S3 Access Points に接続する MCP サーバでの動作 | `C` | - |
