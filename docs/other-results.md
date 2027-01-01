# 他のリポジトリで確認済みの結果

🌐 **言語**: **日本語** | [English](other-results.en.md)

このリポジトリは、クライアントツールの確認に範囲を絞っています。ほかの確認は、Playbook（FSx for ONTAP の S3 Access Points の仕様と上限を持つ別のリポジトリ）と、特定のテーマを受け持つ他の Spoke（別のリポジトリ）が持っています。このリポジトリが確かめていない項目が、他のリポジトリで確かめられているかを、このページで調べられます。値と手順は写さないので、数値は各リンク先で確かめてください。Playbook の[検証結果の所在の索引](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)は、トピックごとに記録の場所を案内します。


> **区分**: 各行の「確認の状況」は、リンク先の文書の区分に従います。「実測」は、リンク先の記録に実機で測った結果があることを指します。このリポジトリで再実行していないので、このリポジトリの確認水準の `M` ではありません（[確認水準の定義](../README.md#確認水準)）。環境（版、構成、日付）はリンク先にあります。リンクの固定は [参照の固定](reference-pins.md) の Playbook のコミットと、入口から参照する Spoke のコミットです。確認日は 2026-12-04（日本時間）です。LucidLink の行だけ 2026-12-24 に再検索しました。2026-12-05 以降に他のリポジトリへ追加された記録は、ここに反映していません。

## 結果のある項目

| 項目 | 確認の状況 | 結果のある場所 | 範囲の注意 |
|---|---|---|---|
| SMB でのファイルの読み取り（S3 API で書いたファイル）。UNIX と NTFS のボリューム | 実測（各回数はリンク先） | [Playbook: S3 Access Points で書いたファイルを NFS と SMB で読むまで](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-points-write-read-over-nfs-versions.md) | 測定は、AD（Active Directory）に参加しない SVM（ONTAP の仮想ストレージサーバー。ワークグループ構成）と Linux の cifs クライアントです。Windows のクライアントと、AD に参加した SVM は、このノートでは測っていません |
| AD に参加した SVM の FlexCache ボリューム（元のボリュームのデータを別の場所に置く、キャッシュのボリューム）での SMB の読み取り（2026-08-10） | 実測（1 件） | 上の Playbook のノートの「新しいキーへの `PutObject` から SMB で読めるまで」の節 | 元のボリュームを直接読んだ測定ではなく、FlexCache ボリュームを通した測定です。このノートの他の測定とは環境が違い、値を比べていません |
| NTFS のボリュームと、Windows 型のファイルシステムユーザーのアクセスポイント | 実測（各 1 回の観測を含む） | [App-Modernization Patterns: 段階 3](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/6eaf78ce74d3340478e0578a45a2e5023c659e04/docs/ja/stage-3-s3-access-points.md)、[段階 1](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/6eaf78ce74d3340478e0578a45a2e5023c659e04/docs/ja/stage-1-multiprotocol.md) | ONTAP 9.19.1P3、単一 AZ、1 ボリュームの構成 |
| 1 つのオブジェクトの上限（アップロード 50 GiB、1 パート 5 GiB）の境界と、50 GiB を超えるファイルの取得 | 実測（各 1 回の観測を含む） | [Playbook: S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)の「方向で非対称なサイズ上限」と、マルチパートの節 | ネットワーク起点がインターネットの構成での測定です。所要時間とサイズの関係は測られていません |
| AI エージェントの ID（`aws:OriginIdentity/Subject`）によるアクセスポイントのポリシーの許可と拒否、VPC を持たないエージェントからの読み取り（2026-12-04） | 実測（各 1 回。対照つき） | [Playbook: VPC 外のエージェントからデータへ届く経路](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/agent-access-routes-after-reinvent-2026.md) | `us-east-1`、ネットワーク起点がインターネットのアクセスポイント、UNIX の `root` のファイルシステムユーザーでの結果です。このリポジトリでは測っていません |
| AWS Lambda からの読み書き | 実測 | [App-Modernization Patterns: 段階 3](https://github.com/Yoshiki0705/FSx-for-ONTAP-App-Modernization-Patterns/blob/6eaf78ce74d3340478e0578a45a2e5023c659e04/docs/ja/stage-3-s3-access-points.md) | ネットワーク起点が VPC のアクセスポイント、Lambda のランタイムは .NET 10 |
| Amazon Athena、AWS Glue、Amazon EMR、Amazon Bedrock、Snowflake の読み取り。Athena と Glue Data Catalog による Iceberg の書き込み | 実測（Iceberg の書き込みは 2026-08-06） | [Lakehouse Integrations: 互換性マトリクス](https://github.com/Yoshiki0705/FSx-for-ONTAP-Lakehouse-Integrations/blob/f40466007701876965e6a7b9edc1387f6f5bf675/docs/en/compatibility-matrix.md) | 英語のページです。ネットワーク起点がインターネットのアクセスポイントでの記録が中心で、VPC 起点では Athena を使えないと書かれています |

## 他のリポジトリにも結果が見つからない項目

次の項目は、Playbook と各 Spoke の `origin/main` を 2026-12-04 に検索して、実測の記録を見つけられませんでした。文書上の記述だけがあります。LucidLink は 2026-12-24 にも再検索し（15 リポジトリ、`origin/main`）、実測の記録は見つかりませんでした。該当したのは、Playbook の所在の索引が、このページを指す 1 行だけです。

| 項目 | 状況 |
|---|---|
| LucidLink Connect、LucidLink のファイルスペース | このリポジトリの手動チェックリストだけです。他のリポジトリに記録なし |
| Microsoft Copilot Studio と Microsoft 365 Copilot から FSx for ONTAP のデータを読む（2027-01-01 に 17 リポジトリの `origin/main` を検索） | 実測の記録なし。Playbook の[判断表](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/decision-trees/ai-agent-service-data-access.md)に 1 行あるだけで、詳細ページは未作成。このリポジトリの[手順書](../patterns/mcp/copilot-studio/README.md)は公式文書の確認までです |

表にない補足です。AWS Transfer Family 経由の制約（リネーム、追記、VPC 起点の拒否）は、他のリポジトリには実機で再現した記録がなく、このリポジトリで実測しました（[2026-12-05 の記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)）。Playbook の[制約ノートの該当節](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md#transfer-family-経由の制約と-1-回の実測)が、ガイドの記述を一次情報として、この記録を補足として転記しています。

記録が増えたときは、この表から上の表へ移します。

## 測らない項目と理由

| 項目 | 理由 |
|---|---|
| セキュリティスタイルが mixed のボリュームに付けたアクセスポイント | 実測の対象にしません。AWS の文書は、mixed を「マルチプロトコルアクセスに必須ではなく、上級者にのみ推奨される」とします（[Updating volumes](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/updating-volumes.html)）。Playbook は「mixed は選ばないでください」と書きます（[ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/multiprotocol-identity/notes/adding-a-protocol-does-not-need-a-clone.md)）。権限の評価が、最後に権限を変更したクライアントの種類で切り替わるためです。互換性マトリクスにも、この構成の行はありません |

「記録なし」と「測らない」は別です。後者は、選ばない構成を測っても、読み手の判断に使えないために置いています。

## 検索の方法

この節は、このリポジトリを変更する人向けです。ツールを選ぶだけなら読む必要はありません。検索の手順と確認日の更新は、[AGENTS.md](../AGENTS.md) の規則 5 にあります。
