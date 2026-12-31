# Playbook と Spoke の関係

🌐 **言語**: **日本語** | [English](spoke-relations.en.md)

このリポジトリ（正式名 FSx-for-ONTAP-S3AccessPoints-Client-Access-Patterns。以下 Client Access Patterns）は、Playbook を入口とする Spoke（テーマごとに分けた別リポジトリ）の 1 つです。もう 1 つの Spoke である Serverless-Patterns とは、どちらも相手の正本ではない関係です。このリポジトリが Serverless-Patterns の文書にリンクすることはあります。

## 分担

| 場所 | 持っているもの |
|---|---|
| [FSx-for-ONTAP-Adoption-Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook)（Playbook） | 全体の入口。FSx for ONTAP のコア仕様のうち他サービスとの選定に影響するもの、S3 Access Points の仕様と上限、横断の規約 |
| Client Access Patterns（このリポジトリ） | クライアントツールの設定手順、手動チェックリスト、ベンチマーク記録、互換性マトリクス |
| [FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns)（Serverless-Patterns） | 後続のサーバーレス処理の実装、ファイルシステムの運用パターン |

仕様と上限は Playbook が持ち、各 Spoke は複製しません。

## そのほかの Spoke
テーマごとの Spoke（VDI を含む Playbook の検証、分析、監視、サイバーレジリエンス、FlexCache、モダナイズ、コンテナ、エッジの AI、VMware の移行）への読み方は、[設計・構築・運用の入口](workload-entry.md)にあります。これらの Spoke の文書は、入口からだけリンクし、参照の固定は [参照の固定](reference-pins.md)の「入口から参照する Spoke」にあります。
## 関係図

```mermaid
flowchart TB
    PB["Playbook<br/>S3 Access Points の仕様と上限<br/>選定に影響するコア仕様・横断の規約"]
    CAP["Client Access Patterns（このリポジトリ）<br/>クライアントツールの手順<br/>互換性マトリクス・チェックリスト・測定記録"]
    SLP["Serverless-Patterns<br/>後続のサーバーレス処理の実装"]
    CAP -->|"コミット SHA 固定でリンク"| PB
    SLP -->|"仕様と上限を委ねる"| PB
    CAP -.->|"新しい制約を Issue / PR の下書きで連絡"| PB
    CAP -.-|"兄弟（リリースタグ固定でリンク）"| SLP
```

図の内容は上の表と次の節で文章にしています。

## 情報の流れ

1. このリポジトリは、Playbook の文書をコミット SHA 固定のリンクで参照します。Serverless-Patterns の文書はリリースタグ固定のリンクで参照します。2 つの値は [docs/reference-pins.md](reference-pins.md) の 1 か所にだけ書かれます。
2. このリポジトリでクライアントツールを使い、Playbook の記述にない S3 Access Points の制約や選定に影響する仕様を見つけたとき、観測した事実、再現手順、環境、成功した対照を Playbook への Issue または PR の下書きにまとめます（[手順](agent/playbook-feedback-flow.md)）。
3. 下書きを提出するかどうかは利用者が決めます。Playbook が反映した後、このリポジトリは固定したコミットを新しいものへ更新します。
4. サーバーレス処理の実装に関する所見は、Serverless-Patterns 向けの下書きにします。

このリポジトリの中身は [README](../README.md) から、仕様と上限は Playbook の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)から読めます。
