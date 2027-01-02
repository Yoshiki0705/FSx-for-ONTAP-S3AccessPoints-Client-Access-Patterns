# 連携先の一覧: AWS サービスと製品、用途、クライアントツール

🌐 **言語**: **日本語** | [English](integrations-map.en.md)

> **区分**: 連携先の動作は、AWS と NetApp の文書、ブログ、著者の検証記事の記述です（閲覧日 2026-11-25、日本時間）。実機で確かめたのは、AWS CLI、s5cmd、rclone、rclone mount、Mountpoint for Amazon S3、File Mover Express、Transfer Family 経由の SFTP の、アクセスポイントに対する操作です。連携先のサービス側の動作は、このリポジトリでは測っていません。

Amazon FSx for NetApp ONTAP（以下 FSx for ONTAP）の S3 Access Points は、S3 の API を読む相手に、ボリュームのファイルを見せます。相手が S3 Access Points を直接読むなら、クライアントツールは出てきません。クライアントツールが関わるのは、データを投入する、確認する、バケットとの間で移す、という操作の側です。

用語と記録の範囲です。実機の確認は、1 構成で各操作を 1 回ずつ実行した記録で、2026-11-24 から 2026-12-21 までにあります（一覧は、[クライアントツールの確認結果](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)の表の前の段落）。他のリポジトリでの確認は、[他のリポジトリで確認済みの結果](other-results.md)にあります。用途の記号（N1〜N8、E1〜E9）と出典の記号（U1〜U28）は、[ユースケース](use-cases.md)の表のものです。Playbook は FSx for ONTAP の S3 Access Points の仕様と上限を持つ別のリポジトリで、ネットワーク起点は、アクセスポイントを使える接続元（VPC かインターネット）です。

## 連携先と用途の対応

区分の違いは、公開された根拠の種類の違いで、製品の優劣ではありません。表にない連携先は、未対応という意味ではなく、このリポジトリが調べていないものです。

| 連携先 | 種別 | 想定用途 | 根拠の区分 | 関わるクライアントツール | 出典 |
|---|---|---|---|---|---|
| Amazon Athena と AWS Glue Data Catalog | AWS サービス | N1、E1: ファイル共有のデータへの SQL 分析 | 公式の想定 | AWS CLI（データ投入と確認） | U6、U5 |
| AWS Glue（Apache Spark、Python シェル、Ray） | AWS サービス | N1、E1: ETL。結果を同じボリュームへ書き戻す | 公式の想定 | AWS CLI（確認） | U6 |
| Amazon Bedrock Knowledge Bases | AWS サービス | N2: 文書共有を元にした RAG | 公式の想定 | AWS CLI（文書の投入と確認） | U6 |
| Amazon Quick（呼称は出典により異なる。表の下の注） | AWS サービス | N2、N3、E1: アクセスポイントのエイリアスを S3 の連携先に指定してナレッジベースにする（U5 の手順）。U7 は、集計済みのデータのダッシュボードと定期実行の自動化も構成例に挙げる | 公式の想定 | AWS CLI（確認） | U5、U7 |
| Amazon Bedrock AgentCore | AWS サービス | N3: MCP ゲートウェイと AWS Lambda から、一覧、読み取り、検索をする | 公式の想定（U7 の構成例） | なし（読むのは AgentCore 側の Lambda。MCP クライアントのパターンはこのリポジトリでは未確認） | U7 |
| Amazon SageMaker | AWS サービス | E1: 機械学習のデータとして読む | 公式の想定 | AWS CLI（確認） | U5、U10 |
| Amazon EMR Serverless | AWS サービス | N1、E1: Spark のジョブ | 公式の想定 | なし | U6 |
| Amazon Redshift と Amazon OpenSearch Service | AWS サービス | E1: 分析とログ分析 | 公式の想定（NetApp のブログの例示。AWS の文書 U6 には記載なし） | なし | U10 |
| AWS Lambda | AWS サービス | N7、E3: ファイル投入の処理、共有データの読み取り | 公式の想定 | AWS CLI（動作確認） | U6、U5 |
| Amazon CloudFront | AWS サービス | N6: HLS 動画の配信 | 公式の想定 | なし | U6 |
| AWS Transfer Family | AWS サービス | N4: 外部との SFTP、FTPS、FTP の受け渡し。前提（ONTAP 9.17.1 以降、エイリアスのみ）と制約（リネームと追記は未対応、ネットワーク起点が VPC のアクセスポイントは拒否される）は、[use-cases の N4](use-cases.md#fsx-for-ontap-を新しく使う利用者の想定用途)にあります（U9）。インターネット起点のアクセスポイントでは動いた | 公式の想定。リネーム、追記、VPC 起点の拒否は 2026-12-05 に実測で再現（[記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)）。インターネット起点で 5.5 GiB のアップロードが成功（1 回、[2026-12-06 の記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)）。サイズの上限の境界は、Playbook の[検証結果の所在の索引](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)から引ける | OpenSSH の `sftp`（各操作 1 回） | U6、U9 |
| Amazon S3 の汎用バケット | AWS サービス | N5、E4a、E4b: サーバー側コピー（`CopyObject`、`UploadPartCopy`） | 公式の想定。バケット→ボリュームを、このリポジトリの検証で測定。ボリューム→バケットは 2026-11-27 に成功、2027-01-01 の再実行で `AccessDenied`（[2027-01-01 の記録](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.md)） | AWS CLI、s5cmd、rclone | U8、Playbook、記録 |
| S3 Batch Operations | AWS サービス | E4a、E4b: 大量のコピーのジョブ | 公式の想定に加えて、[Playbook の記録](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md) | なし（このリポジトリの検証では実行していない） | Playbook |
| Dremio Cloud | 外部製品 | E8a: 読み取りと、結果の書き戻し | 公式の想定（NetApp と、ほぼ同じ内容の Dremio 自身のブログ） | なし | U11、U12 |
| Snowflake | 外部製品 | E8b: 外部テーブル。検証 2026-05、読めた。条件は [use-cases の E8 の注](use-cases.md#すでに-fsx-for-ontap-を使っている利用者の想定用途) | 公開事例（著者の記事、1 環境） | なし | U13 |
| Databricks | 外部製品 | E8c: 検証 2026-05、一部だけ読めた。条件は [use-cases の E8 の注](use-cases.md#すでに-fsx-for-ontap-を使っている利用者の想定用途) | 公開事例（著者の記事、1 環境） | なし | U14 |
| ファイルパスとして使うアプリ | アプリ | N8: S3 API を使えないアプリへのファイルパスの提供。第一候補は NFS か SMB のマウント（[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)） | 出典なし。マウントと基本操作は確認 | Mountpoint for Amazon S3、rclone mount | 記録 |
| 転送・ストリーミング製品 | 外部製品 | E9: File Mover Express（awslabs の OSS）、LucidLink Connect。利用者の課題と確かめた範囲は[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約) | 出典なし。File Mover Express は 2026-12-06 に確認（アップロードは失敗） | 各製品（手動チェックリスト） | tool-facts、U20、U21 |

Amazon Quick の呼称は、U5 が Quick Suite、U7 が AWS Quick と Quick Sight と書いています。同じサービスの時期の違いかは確認していません。

## クライアントツールごとの関わり

ツールごとの利用者の課題、確かめた範囲、制約は[ツールごとの確認結果](tool-results.md)にあります。この表は、ツールがどの用途と連携先に関わるかを引くためのものです。表の N と E で始まる記号は[ユースケース](use-cases.md)の用途の記号、U で始まる記号は出典の記号です。

| ツール | 関わる連携と用途 | 関連する操作の実測（用途の実測ではない） | パターン |
|---|---|---|---|
| AWS CLI | データの投入と確認（N1 SQL 分析、N2 RAG、N7 サーバーレス処理、E1 分析と AI の読み手の追加、E3 共有データの読み取り）、サーバー側コピーの呼び出し（N5、E4a、E4b。FSx for ONTAP ユーザーガイドの手順が使う、U16） | 一覧、取得、書き込み、マルチパート、削除、サーバー側コピー、完了していないマルチパートアップロードの一覧と中止 | [patterns/ingest/aws-cli](../patterns/ingest/aws-cli/README.md) |
| s5cmd | 多数のファイルをボリュームへ一括で入れる（E6 大量のファイルの並列転送、[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)） | 一覧、取得、書き込み、削除、サーバー側コピー。5,000 個の一括書き込み（性能は未測定） | [patterns/ingest/s5cmd](../patterns/ingest/s5cmd/README.md) |
| rclone | 他のストレージからボリュームへの移行と同期（E7 ほかのクラウドやストレージとの同期、[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)）。rclone mount は端末からのマウント | 一覧、取得、書き込み、削除、サーバー側コピー、`sync` の差分判定、rclone mount の操作、Google Cloud Storage の公開バケットからの直接コピー。バケットからアクセスポイントへのサーバー側コピーには `--s3-storage-class FSX_ONTAP` が要った（アクセスポイントからバケットへは `STANDARD`。ローカルや他のクラウドからのコピーは指定なしで成功した） | [patterns/ingest/rclone](../patterns/ingest/rclone/README.md) |
| Mountpoint for Amazon S3 | S3 向けに組んだ計算環境から、NAS 側で作られたデータを読む（N8 ファイルパスの提供） | エイリアスと ARN でのマウント、新規書き込み、読み出し、`--allow-overwrite --allow-delete` での上書きと削除 | [patterns/streaming/mountpoint-for-amazon-s3](../patterns/streaming/mountpoint-for-amazon-s3/README.md) |
| MCP クライアント（Kiro、Claude Desktop、Microsoft Copilot Studio） | AI クライアントからの一覧、読み取り、検索（N3 に近い構成） | なし（出典なし） | [patterns/mcp](../patterns/mcp/kiro/README.md) |
| 転送・ストリーミング製品 | E9 ファイル転送・ストリーミング製品の利用 | なし（手動チェックリストを利用者が記入） | [checklists/vendor](../checklists/vendor/file-mover-express/CHECKLIST.md) |

## 連携先から見た入口の選び方

連携先ごとに、入口は次の 3 つに分かれます。アクセスポイントへ通す 5 つの経路の全体は、[ユースケースの経路の選び方](use-cases.md#アクセスポイントへ通す経路の選び方)にあります。この 3 つは、その 5 つのうち 3 つに当たります。5 つの経路の選び方はユースケースの表が、ツールを選ぶ段階の確認項目と失敗の場面は[選び方](how-to-choose.md)が正本です。この節の表は、連携先から見た入口の正本です。

| 入口 | 向く場面 | 制約 |
|---|---|---|
| サービスがアクセスポイントを直接読む | 連携先が S3 API に対応している（Athena、Glue、Bedrock Knowledge Bases など） | アクセスポイントが対応する S3 操作の範囲に収まること。連携先ごとの設定（例: Snowflake のステージ）が要る |
| クライアントツールでバケットへ移してから読ませる | 連携先がバケットを前提にする、またはバケットの機能（ライフサイクル、イベント通知）が要る | 複製が 2 か所になる。コピーされるのは中身だけで、所有者、モード、更新時刻は、コピー先の設定とコピーした時刻になった（Playbook の実測。ファイルシステムユーザーが root の構成のみ）。コピーは同一リージョン内（U8） |
| ボリュームを NFS や SMB でマウントする | ファイルのパスを使うアプリが読み書きする | クライアントからボリュームへのネットワーク到達と、マウントの権限が要る。NFS や SMB で接続できない端末や、S3 向けに組んだ計算環境からは、rclone mount や Mountpoint でアクセスポイントをマウントする形もある（[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)） |

仕様と上限は、Playbook の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)が一次の情報です。ここには複製しません。
