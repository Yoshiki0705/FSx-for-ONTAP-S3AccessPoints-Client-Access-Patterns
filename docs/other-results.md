# 他のリポジトリで確認済みの結果

このリポジトリは、クライアントツールの確認に範囲を絞っています。ほかの確認は、Playbook と他の Spoke が持っています。このページは、S3 Access Points の利用で、このリポジトリが測っていないが、他のリポジトリに記録があるものを、記録のある場所へ案内します。値や手順は写さないので、数値は各リンク先で確かめてください。Playbook の[検証結果の所在の索引](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/a65f59f91ec2b13579a8db8c15e9223a13aa7548/docs/ja/reference/verification-evidence-locator.md)は、トピックごとに記録の場所を案内します。

🌐 **言語**: **日本語** | [English](other-results.en.md)

> **区分**: 各行の「確認の状況」は、リンク先の文書の区分に従います。このリポジトリで再実行はしていません。環境（版、構成、日付）はリンク先にあります。リンクの固定は [参照の固定](reference-pins.md) の Playbook のコミットと、各行に書いた他の Spoke のコミットです。確認日は 2026-12-04（日本時間）です。

## 結果のある項目

| 項目 | 確認の状況 | 結果のある場所 | 範囲の注意 |
|---|---|---|---|
| SMB でのファイルの読み取り（S3 API で書いたファイル）。UNIX と NTFS のボリューム | 実測（各回数はリンク先） | [Playbook: S3 Access Points で書いたファイルを NFS と SMB で読むまで](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/a65f59f91ec2b13579a8db8c15e9223a13aa7548/docs/ja/domains/data-utilization/notes/s3-access-points-write-read-over-nfs-versions.md) | 測定は、AD に参加しない SVM（workgroup）と Linux の cifs クライアントです。Windows のクライアントと、AD に参加した SVM は、このノートでは測っていません |
| AD に参加した SVM の FlexCache ボリュームでの SMB の読み取り（2026-08-10） | 実測（1 件） | 上の Playbook のノートの「新しいキーへの `PutObject` から SMB で読めるまで」の節 | 元のボリュームを直接読んだ測定ではなく、FlexCache ボリュームを通した測定です。このノートの他の測定とは環境が違い、値を比べていません |
| NTFS のボリュームと、Windows 型のファイルシステムユーザーのアクセスポイント | 実測（各 1 回の観測を含む） | [App-Modernization Patterns: 段階 3](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/f28e0f992081ecde8d3d73778a7628ef81d1ea43/docs/ja/stage-3-s3-access-points.md)、[段階 1](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/f28e0f992081ecde8d3d73778a7628ef81d1ea43/docs/ja/stage-1-multiprotocol.md) | ONTAP 9.19.1P3、単一 AZ、1 ボリュームの構成 |
| 1 つのオブジェクトの上限（アップロード 50 GiB、1 パート 5 GiB）の境界と、50 GiB を超えるファイルの取得 | 実測（各 1 回の観測を含む） | [Playbook: S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/a65f59f91ec2b13579a8db8c15e9223a13aa7548/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)の「方向で非対称なサイズ上限」と、マルチパートの節 | ネットワーク起点がインターネットの構成での測定です。所要時間とサイズの関係は測られていません |
| AWS Lambda からの読み書き | 実測 | [App-Modernization Patterns: 段階 3](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/f28e0f992081ecde8d3d73778a7628ef81d1ea43/docs/ja/stage-3-s3-access-points.md) | ネットワーク起点が VPC のアクセスポイント、Lambda のランタイムは .NET 10 |
| Amazon Athena、AWS Glue、Amazon EMR、Amazon Bedrock、Snowflake の読み取り。Athena と Glue Data Catalog による Iceberg の書き込み | 実測（Iceberg の書き込みは 2026-08-06） | [Lakehouse Integrations: 互換性マトリクス](https://github.com/Yoshiki0705/fsxn-lakehouse-integrations/blob/84724f54d7510016718002e6a16fec540ef88378/docs/en/compatibility-matrix.md) | 英語のページです。ネットワーク起点がインターネットのアクセスポイントでの記録が中心で、VPC 起点では Athena を使えないと書かれています |

## 他のリポジトリにも結果が見つからない項目

次の項目は、Playbook と各 Spoke の `origin/main` を 2026-12-04 に検索して、実測の記録を見つけられませんでした。文書上の記述だけがあります。

| 項目 | 状況 |
|---|---|
| AWS Transfer Family 経由の制約（リネーム、追記、サイズ）の自環境での再現 | Playbook のノートが、再現は答えない範囲だと書いています。設定の要件は [Transfer Family の文書](https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html)にあります |
| File Mover Express、LucidLink Connect、LucidLink Suite | このリポジトリの手動チェックリストだけです。他のリポジトリに記録なし |

記録が増えたときは、この表から上の表へ移します。

## 測らない項目と理由

| 項目 | 理由 |
|---|---|
| セキュリティスタイルが mixed のボリュームに付けたアクセスポイント | 実測の対象にしません。AWS の文書は、mixed を「マルチプロトコルアクセスに必須ではなく、上級者にのみ推奨される」とします（[Updating volumes](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/updating-volumes.html)）。Playbook は「mixed は選ばないでください」と書きます（[ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/a65f59f91ec2b13579a8db8c15e9223a13aa7548/docs/ja/domains/multiprotocol-identity/notes/adding-a-protocol-does-not-need-a-clone.md)）。権限の評価が、最後に権限を変更したクライアントの種類で切り替わるためです。互換性マトリクスにも、この構成の行はありません |

「記録なし」と「測らない」は別です。後者は、選ばない構成を測っても、読み手の判断に使えないために置いています。

## 検索の方法

Playbook の `tools/spoke_search.py` が、他のリポジトリを `origin/main` の内容で横断検索します。作業コピーは読みません。

```bash
make spoke-search Q='"Transfer Family" "access point"'
```

「実施していない」「測っていない」と書く前に実行します。手順は [AGENTS.md](../AGENTS.md) の規則 5 にあります。
