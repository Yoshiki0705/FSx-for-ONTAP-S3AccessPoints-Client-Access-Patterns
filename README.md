# FSx for ONTAP S3 Access Points クライアントアクセスパターン

🌐 **言語**: **日本語** | [English](README.en.md)

このリポジトリは、Amazon FSx for NetApp ONTAP（以下 FSx for ONTAP）の S3 Access Points（ボリュームに S3 API の入口を付ける機能）を、AWS CLI、s5cmd、rclone、Mountpoint for Amazon S3 などのクライアントツールで使うための情報を集めています。実機の確認結果、ツールの選び方、設定の手順を載せます。

**なぜ作ったか:** AWS のユーザーガイドの [Access point compatibility](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html)（アクセスポイントで使える S3 操作の一覧。以下「AWS の対応表」）に載る操作と、ツールが既定で送る操作は、同じではありません。文書だけでは、どのツールがどこで失敗するかが分かりません。実機で見つかった例は次の 3 つです（各 1 回）。

- ローカルのファイルをアクセスポイントへ上げる `aws s3 cp --no-overwrite` は、既存のキーを上書きしない条件付き書き込み（`If-None-Match: *`）を送り、アクセスポイントが `NotImplemented` を返して失敗しました。
- rclone のバケットからアクセスポイントへのサーバー側コピーは、コピー元のストレージクラスをそのままコピー先への要求に付けて送ります。汎用バケットのオブジェクトは `STANDARD` として送られ、アクセスポイントが受け付ける `FSX_ONTAP` ではないので、`InvalidStorageClass` で失敗しました。`--s3-storage-class FSX_ONTAP` を付けると成功しました。クライアントが送る要求の中身は、AWS に接続せず手元で立てた模擬の S3 エンドポイントで確かめました（[2026-12-24 の記録](benchmarks/records/2026-12-24-client-request-check.md)）。
- File Mover Express 1.2.0（awslabs が公開している、監視フォルダのファイルを S3 へ送るツール）のアップロードは、設定のストレージクラスにかかわらず `InvalidStorageClass` で失敗しました。

**こんな方に向いています:** FSx for ONTAP のデータを、スクリプトや定期ジョブから S3 API で扱う構成を検討していて、ツールを選ぶ前に既定の動作で失敗する場面を知りたい方。

**次に開く文書:** ツールを選ぶ → [選び方](docs/how-to-choose.md)。自分のツールで何が失敗したかを引く → [ツールごとの確認結果](docs/tool-results.md)。設定手順を見る → [ツール別の手順書の一覧](patterns/README.md)。

![クライアントツール 4 つ（EC2 上）が S3 Access Points 経由でボリュームを S3 API で使う。汎用バケットとはサーバー側コピーで双方向につながり、Athena、Bedrock、Lambda、Transfer Family が S3 API で読む構成の図](docs/images/s3ap-client-access-overview.svg)

図 1: クライアントツール、S3 Access Points、ボリューム、バケット、後続の AWS サービスの関係。図に出る後続のサービスのうち、Transfer Family は、このリポジトリで SFTP の操作を実測しました（[記録](benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)）。Lambda、Athena、Bedrock は[他のリポジトリに実測の記録](docs/other-results.md)があります。

## 読み始める場所

| 知りたいこと | 読む文書 |
|---|---|
| VDI、階層化した SMB や NFS、性能、コスト、データ保護、データ活用を、設計、構築、運用の段階から引く入口（Playbook と他の Spoke を含む） | [docs/workload-entry.md](docs/workload-entry.md) |
| 自分の用途に合うツールの選び方 | [docs/how-to-choose.md](docs/how-to-choose.md) |
| ツールごとの確認状況（確認水準 `M`、`D`、`C` の意味は[下の表](#確認水準)）と、何を確かめ何が失敗したか | [docs/compatibility-matrix.md](docs/compatibility-matrix.md)、[docs/tool-results.md](docs/tool-results.md) |
| 特定のツールの設定手順と既知の失敗 | [ツール別の手順書の一覧](patterns/README.md)（12 ツールの表） |
| バケットとボリュームの間のサーバー側コピー | [docs/server-side-copy.md](docs/server-side-copy.md) |
| ツールの版とアクセスポイントの指定方法、Mountpoint と S3 Access Points の関係 | [docs/tool-facts.md](docs/tool-facts.md)、[docs/mountpoint-vs-s3-access-points.md](docs/mountpoint-vs-s3-access-points.md) |
| 設計: アクセスポイントを通した要求が通る 2 つの確認（ポリシー、ファイルの権限）と、ネットワーク起点（VPC かインターネットか）の選び方 | [図](docs/images/s3ap-access-point-design.svg)、[`pcuser` の上書きの記録](benchmarks/records/2026-12-06-overwrite-permission-pcuser.md)、[ネットワーク起点の選び方](docs/use-cases.md#vpc-かインターネットかのネットワーク起点の選び方) |
| 運用: 完了していないマルチパートアップロードの片付けと、バケットと同じ前提で外れる点（Lifecycle の非対応、SFTP、サーバー側コピー） | [片付けの手順とスクリプト](patterns/ingest/aws-cli/README.md)、[図](docs/images/s3ap-operations-limits.svg)、[2026-12-21 の記録](benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.md) |
| どんな場面で使われるか、どの AWS サービスとつながるか | [docs/use-cases.md](docs/use-cases.md)、[docs/integrations-map.md](docs/integrations-map.md) |
| 他のリポジトリで確認済みの結果（SMB、50 GiB、Lambda、Athena など） | [docs/other-results.md](docs/other-results.md) |

AI エージェント向けの索引は [llms.txt](llms.txt) と [AGENTS.md](AGENTS.md) にあります。

## 確認した範囲

すべて 1 構成、各操作 1 回の確認で、性能の数値はありません。日付は各記録の実施日で、時刻の基準は記録の環境欄に書いてあります。

- 2026-11-24: AWS CLI、s5cmd、rclone、Mountpoint for Amazon S3 の 4 ツール（[記録](benchmarks/records/2026-11-24-client-tools-stage3.md)）
- 2026-11-27: サーバー側コピーの逆向き（ボリュームからバケット）、大きなオブジェクト、NFS との併用、アクセスポイントの作り分け（[記録](benchmarks/records/2026-11-27-client-tools-additional.md)）
- 2026-11-30: s5cmd が 6 GiB のコピーで使う API、`rclone check` の結果、`force_path_style = true`、完了していないマルチパートアップロードの使用量（[記録](benchmarks/records/2026-11-30-client-tools-followup.md)）
- 2026-12-05: AWS Transfer Family の SFTP の操作と、AWS CLI 2.43.2（[記録](benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)）
- 2026-12-06: s5cmd、rclone、rclone mount、File Mover Express からボリュームへデータを集める操作（[記録](benchmarks/records/2026-12-06-client-tools-aggregation.md)。File Mover Express 1.2.0 のアップロードは失敗）、前に測っていなかった項目の再確認（[記録](benchmarks/records/2026-12-06-unmeasured-items-recheck.md)）、`pcuser` のアクセスポイントでの上書きと権限（[記録](benchmarks/records/2026-12-06-overwrite-permission-pcuser.md)）
- 2026-12-21: Google Cloud Storage から rclone でアクセスポイントへ直接コピーする操作と、完了していないマルチパートアップロードを片付けるスクリプト（[記録](benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.md)）
- 2026-12-24: クライアントの要求の確認（[記録](benchmarks/records/2026-12-24-client-request-check.md)）。AWS に接続せず、手元で立てた模擬の S3 エンドポイントで、rclone、AWS CLI、s5cmd が送る要求のヘッダーだけを確かめました。FSx for ONTAP の応答を再現した結果ではなく、成功や失敗を示す記録ではありません。
- 2026-12-25: `rclone sync` の削除、容量不足の復旧、同時更新、リモートを分けたコピーの実機確認（[記録](benchmarks/records/2026-12-25-sync-capacity-concurrency-checks.md)）。1 構成で各操作を 1 回ずつ実行したサンプル測定です。
- 2026-12-25: アクセスポイントの前提を確かめる ONTAP CLI コマンドの実機確認（[記録](benchmarks/records/2026-12-25-ontap-cli-prerequisite-commands.md)）。読み取りだけのコマンドを 1 回ずつ実行しました。記録と手順書が前提にする仕様を AWS の文書と照らした結果は、[仕様と観測の突き合わせ](docs/spec-crosscheck.md)にあります。
- 2026-12-25: ONTAP の object store server がある SVM へのアクセスポイントの取り付け（[記録](benchmarks/records/2026-12-25-object-store-server-svm-check.md)）。専用の SVM で、取り付けが `FAILED` になり、サーバーを消すと成功することを 1 回ずつ確かめました。
- 2027-01-01: アクセスポイントをコピー元にしたサーバー側コピーの再実行（[記録](benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.md)）。アクセスポイントからバケットへの `CopyObject` と `UploadPartCopy` は `AccessDenied`、取得とバケットからアクセスポイントへのコピーは成功しました。1 構成で各操作を 1 回ずつ実行しました。

LucidLink は、Enterprise プランの契約が要るため試していません。利用者が手元で記入するチェックリストは [checklists/vendor](checklists/vendor) にあります。ツールごとの利用者の課題と確かめた範囲は、[ツールごとの確認結果の表](docs/tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)にあります。変更の履歴は [CHANGELOG.md](CHANGELOG.md)（英語）にあります。

## 対象ツール

| 群 | ツール | ディレクトリ |
|---|---|---|
| 取り込み・転送 | AWS CLI、rclone、s5cmd、AWS Transfer Family、File Mover Express | [patterns/ingest](patterns/ingest) |
| ストリーミング・マウント | Mountpoint for Amazon S3、rclone mount、LucidLink Connect、LucidLink のファイルスペース | [patterns/streaming](patterns/streaming) |
| MCP クライアント | Kiro、Claude Desktop、Microsoft Copilot Studio | [patterns/mcp](patterns/mcp) |

12 ツールの手順書は、[ツール別の手順書の一覧](patterns/README.md)の表から 1 つずつ開けます。商用ツール（File Mover Express、LucidLink の 2 製品）は、手元で確認できる範囲の手動チェックリストを [checklists/vendor](checklists/vendor) に置きます。エージェントは商用ツールを操作しません。

## 確認水準

| 記号 | 水準 | 意味 |
|---|---|---|
| `C` | `candidate` | 未確認（公式ドキュメントでも実機でも確かめていない）。数値を書かない |
| `D` | `documented` | 公式ドキュメントに書かれている。URL と確認日を付ける |
| `M` | `measured` | このリポジトリの実機で実行し、結果（成功か失敗か）を記録に残した。成功を意味しない。失敗したセルは `M（失敗）` と書く。記録へのリンクを付ける |
| `-` | 対象外 | そのツールに当てはまらない列に付ける |

マトリクスの「ツールが使う S3 操作と対応表の照合」の節では、`M` は、そのツールがその操作を発行したことを、デバッグログか CloudTrail で確かめたことを指します。操作の成否は別に書きます。詳細は [docs/compatibility-matrix.md](docs/compatibility-matrix.md) にあります。

用途の想定（[ユースケース](docs/use-cases.md)）の「公開事例」「公式の想定」「出典なし」は、この表の確認水準とは別の区分です。

## このリポジトリの位置づけ

S3 Access Points の仕様、上限、選定に影響する FSx for ONTAP のコア仕様は、全体の入口である [FSx-for-ONTAP-Adoption-Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook)（以下 Playbook）が持ちます。このリポジトリは、Playbook を入口とする Spoke（テーマごとに分けた別リポジトリ）の 1 つです。仕様は複製せず、リンクで参照します。後続のサーバーレス処理の実装は、もう 1 つの Spoke である [FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns](https://github.com/Yoshiki0705/FSx-for-ONTAP-S3AccessPoints-Serverless-Patterns)（以下 Serverless-Patterns）が持ちます。3 つのリポジトリの分担と関係は [docs/spoke-relations.md](docs/spoke-relations.md) に表と図で示しています。

Playbook へのリンクはコミット SHA に、Serverless-Patterns へのリンクはリリースタグに固定しています。値は [docs/reference-pins.md](docs/reference-pins.md) だけに書き、`make drift` が全リンクと照合します。仕様や上限を知りたいときは、まず Playbook の [S3 Access Points の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) を読んでください。

## 開発環境の準備と検査

このリポジトリを変更する方向けの手順です。ツールを選ぶだけなら読む必要はありません。貢献の規則は [CONTRIBUTING.md](CONTRIBUTING.md)、脆弱性や秘密情報の混入の連絡は [SECURITY.md](SECURITY.md)、言語の追加は [docs/adding-a-language.md](docs/adding-a-language.md) にあります。

1. `make install` で開発依存を入れる（ruff を固定した版で入れます）。
2. `make all` で、lint、ゲート、テスト、シークレットスキャンを実行する。
3. 新しいパターンは [docs/templates](docs/templates) の雛形から作る。
4. 実機ベンチマークは、費用の見込みと後片付けの手順を示して承認を得てから、手動で実行する（[benchmarks/README.md](benchmarks/README.md)）。

## ライセンス

MIT。[LICENSE](LICENSE) を参照してください。
