# ユースケース: S3 Access Points とクライアントツールが使われる場面

🌐 **言語**: **日本語** | [English](use-cases.en.md)

> **区分**: このページの用途は、公開された文書と記事から集めた想定で、実機で確かめた範囲ではありません。用途そのものの性能、費用、運用の確認は含みません。

Amazon FSx for NetApp ONTAP（以下 FSx for ONTAP）のボリュームに S3 Access Points を付けると、NFS や SMB で置いたファイルを S3 の API で読み書きできます。このページは、自分の用途（分析、RAG、SFTP の受け渡し、バケットとの間のコピー、定期ジョブなど）が想定されているか、その想定が公開事例と公式の想定のどちらに基づくかを引くためのページです。クライアントツールごとの結果と制約は、[クライアントツールの確認結果](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)にあります。

Playbook は、FSx for ONTAP の S3 Access Points の仕様と上限、選定の判断を持つ別のリポジトリです（[Adoption-Playbook](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook)）。このページは Playbook の記述を写さず、リンクで指します。

| 知りたいこと | 読む節 |
|---|---|
| 想定されている用途と、その根拠が公開事例か公式の想定か | [新規利用者の想定用途](#fsx-for-ontap-を新しく使う利用者の想定用途)、[既存利用者の想定用途](#すでに-fsx-for-ontap-を使っている利用者の想定用途)、[根拠の区分](#根拠の区分と表を判断に使える範囲) |
| 新規と既存の利用者で、最初に何を決めるか | [新規と既存の利用者で最初に決めることの違い](#新規と既存の利用者で最初に決めることの違い) |
| アクセスポイントへ通す経路（S3 API、NFS・SMB、Mountpoint、バケットへのコピー）の選択 | [アクセスポイントへ通す経路の選び方](#アクセスポイントへ通す経路の選び方) |
| VPC の外のサービス（Transfer Family、Snowflake）を使うときに、ネットワーク起点（アクセスポイントを使える接続元。作るときに VPC かインターネットを選ぶ）をどちらにするか | [VPC かインターネットかのネットワーク起点の選び方](#vpc-かインターネットかのネットワーク起点の選び方) |
| 自分のツール（AWS CLI、s5cmd、rclone、rclone mount、Mountpoint、File Mover Express、LucidLink）で何を確かめ、何が制約か | [クライアントツールの利用者の課題と FSx for ONTAP への集約](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)。ツールを選ぶ段階の確認項目は[選び方](how-to-choose.md) |
| 完了していないマルチパートアップロードの片付け | 下の用途 E5 と、[片付けの手順](../patterns/ingest/aws-cli/README.md) |
| 使いたい AWS サービスや製品に、クライアントツールが関わるか | [連携先の一覧](integrations-map.md) |
| 自分が確かめていない項目（SMB、50 GiB、Athena など）が、他のリポジトリで確かめられているか | [他のリポジトリで確認済みの結果](other-results.md) |
| オンプレミスの ONTAP の S3 NAS バケットと、S3 Access Points の違い（参考） | [オンプレミスの S3 NAS バケットと S3 Access Points の違い](#オンプレミスの-s3-nas-バケットと-s3-access-points-の違い) |

## 根拠の区分と表を判断に使える範囲

出典の閲覧日は 2026-11-25（日本時間。U16〜U28 は出典一覧の各行に記載）です。実機で確かめたのは、AWS CLI、s5cmd、rclone、rclone mount、Mountpoint for Amazon S3、File Mover Express、Transfer Family 経由の SFTP の、アクセスポイントに対する操作です。1 構成で各操作を 1 回ずつ実行し、2026-11-24 から 2026-12-21 までの記録にあります（記録の一覧は、[クライアントツールの確認結果](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)の表の前の段落）。

| 区分 | 意味 | 扱い |
|---|---|---|
| 公開事例 | 第三者または著者が、実際の環境で試した結果を公開している | 出典の環境と日付を添える。ほかの環境で同じとは書かない |
| 公式の想定 | AWS または NetApp の文書、ブログ、構成例が、その用途を想定として書いている | 「動く」とは書かず、「想定されている」と書く |
| 出典なし | 公開された出典がなく、検証した操作から考えた使い方（`C`、未確認） | 数値を書かない。確かめるまで「出典なし」のままにする |

用途の表には「関連する操作の実測」の列を置きます。これは用途の実測ではありません。このリポジトリの記録で動作を確かめた操作の名前だけを書き、用途そのもの（性能、運用、整合）の確認は含みません。この列が「なし」の行でも、Athena、Glue、Lambda、Snowflake など連携先の動作は、Playbook と他の Spoke（Playbook を入口にして特定のテーマを受け持つ別のリポジトリ。このリポジトリは、クライアントツールを受け持つ Spoke）に記録があるものを[他のリポジトリで確認済みの結果](other-results.md)にまとめています。記録の場所は、Playbook の[検証結果の所在の索引](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)でも引けます。

公式の想定は、導入や調達、監査の根拠には使えません。製品ごとに区分が違うのは、公開された根拠の種類が違うためで、製品の優劣ではありません。

## FSx for ONTAP を新しく使う利用者の想定用途

「新しく使う」は、これから FSx for ONTAP を入れる、または入れる前に S3 側の要件を決めたい利用者です。

| # | 用途 | 内容 | 根拠の区分 | 関連する操作の実測（用途の実測ではない） | 関わるクライアントツール | 出典 |
|---|---|---|---|---|---|---|
| N1 | ファイル共有のデータへの SQL 分析 | NFS や SMB に置かれたファイルを、Amazon Athena と AWS Glue Data Catalog で問い合わせる | 公式の想定 | なし | AWS CLI（データ投入と確認） | U6 |
| N2 | 文書共有を元にした RAG | Amazon Bedrock Knowledge Bases が、共有に置かれた文書を読み込む。アクセスポイントを通した読み取りは、アクセスポイントに設定した 1 つのファイルシステムユーザー（ONTAP がボリュームのファイル権限を評価するときのユーザー。UNIX のボリュームには UNIX のユーザー、NTFS のボリュームには Windows のユーザーを指定する）の権限で評価される（[Managing access point access](https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/s3-ap-manage-access-fsxn.html)）。文書の更新を反映する方法（同期の再実行など）は、出典に書かれておらず未確認 | 公式の想定 | なし | AWS CLI（文書の投入と確認） | U6、U5 |
| N3 | EDA のログの AI 分析 | NFS に書かれたシミュレーションのログを、Amazon Quick と Amazon Bedrock AgentCore から読む構成例 | 公式の想定（U7 の構成例） | なし | なし（サービスが直接読む） | U7 |
| N4 | 外部との SFTP 受け渡し | AWS Transfer Family の SFTP、FTPS、FTP の入口を、アクセスポイントの先のボリュームにつなぐ。前提（U9）: ONTAP 9.17.1 以降。ファイルシステムとアクセスポイントが同一リージョン・同一アカウント。指定はエイリアスのみ（ARN は不可）。制約: リネームと追記は未対応で、WinSCP の一時ファイル名のアップロードは失敗する。Transfer Family は VPC の外から要求するので、ネットワーク起点が VPC のアクセスポイントは拒否され、インターネット起点では動いた | 公式の想定 | SFTP の操作（各 1 回）。リネーム、一時名からのリネーム、追記は失敗し、VPC 起点は拒否された（[2026-12-05 の記録](../benchmarks/records/2026-12-05-transfer-family-and-awscli-2-43-2.md)）。インターネット起点で 1 MiB と 5.5 GiB のアップロードが成功した（5.5 GiB は 1 回、[2026-12-06 の記録](../benchmarks/records/2026-12-06-unmeasured-items-recheck.md)）。サイズの上限の境界は、Playbook の[検証結果の所在の索引](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/reference/verification-evidence-locator.md)から引ける | なし（Transfer Family が API を呼ぶ） | U6、U9 |
| N5 | バケットのデータをボリュームへ初期投入 | パートナーのバケットのデータを、マウントせずにボリュームへコピーする | 公式の想定 | バケット→ボリュームのコピー（AWS CLI、s5cmd、rclone） | AWS CLI、s5cmd、rclone | U8 |
| N6 | 動画のストリーミング配信 | ボリュームの HLS 動画を Amazon CloudFront で配信する | 公式の想定 | なし | なし | U6 |
| N7 | ファイル投入のサーバーレス処理 | AWS Lambda でサムネイルの生成、文書からのテキスト抽出、音声の書き起こしをする | 公式の想定 | なし | AWS CLI（動作確認） | U6 |
| N8 | アプリが S3 API を使えない環境へのファイルパス提供 | S3 API を前提にしないアプリへ、アクセスポイントをファイルパスとして見せる。ファイルのパスを使うアプリの第一候補は NFS か SMB のマウントで、AWS のブログもこの形を示している。rclone mount は NFS や SMB で接続できない端末から、Mountpoint は S3 向けに組んだ計算環境から使う選択肢になる（[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)） | 出典なし | Mountpoint と rclone mount のマウントと基本操作 | Mountpoint for Amazon S3、rclone mount | 記録 |

新しく使う利用者には、データの置き場所を決める選択肢が最初にあります。ボリュームを正本にしてアクセスポイントで読む、バケットを正本にして必要な分だけをボリュームへコピーする、の 2 つです。N5 は後者の入口です。

## すでに FSx for ONTAP を使っている利用者の想定用途

「すでに使っている」は、NFS や SMB のアプリがボリュームを使っている利用者です。既存のアプリは変えず、読み手を足す用途が中心です。

| # | 用途 | 内容 | 根拠の区分 | 関連する操作の実測（用途の実測ではない） | 関わるクライアントツール | 出典 |
|---|---|---|---|---|---|---|
| E1 | 既存の NAS データへ分析と AI の読み手を足す | アプリは NFS や SMB のまま、Amazon SageMaker、Amazon Athena、AWS Glue などが同じデータを読む | 公式の想定 | なし | AWS CLI | U5、U10 |
| E2 | オンプレミスの ONTAP から移したデータの S3 利用 | SnapMirror で FSx for ONTAP へ移したデータに、アクセスポイントで S3 の読み手をつなぐ | 公式の想定（NetApp と Dremio の、ほぼ同じ内容のブログ 2 本） | なし | なし | U10、U11、U12 |
| E3 | サーバーレスとコンテナのアプリが共有データを読む | 設定ファイル、参照データ、コンテンツ、モデルのファイルなどを、S3 API で読む | 公式の想定 | なし | AWS CLI | U5 |
| E4a | バケットからボリュームへのサーバー側コピー | バケットのデータをボリュームへ入れる（パートナーのバケットからの取り込みなど） | 公式の想定（U8） | バケット→ボリュームのコピー（3 ツール） | AWS CLI、s5cmd、rclone | U8、記録 |
| E4b | ボリュームからバケットへのサーバー側コピー | アーカイブ用のストレージクラスへの退避、バケットの機能（ライフサイクル、イベント通知）の利用、他チームのバケットへの書き出し。出典: 退避、ライフサイクル、イベント通知の記述は Playbook のノートにあり、U8 にはない | 公式の想定（U8 はコピー自体、Playbook の[ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md)が用途） | ボリューム→バケットのコピー（4 つのコピーの方法、2026-11-27）。2027-01-01 の再実行では `AccessDenied`（[2027-01-01 の記録](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.md)）。Playbook も 2026-12-21 に同じ向きの `AccessDenied` を記録している | AWS CLI、s5cmd、rclone（rclone は `--s3-storage-class STANDARD` が要る） | U8、記録、Playbook |
| E5 | 定期ジョブでのバックアップ、同期、取り込み | cron や定期ジョブから、ボリュームのファイルをバケットや他のストレージと同期する。制約: アクセスポイントは S3 のイベント通知に対応しないので、更新の検知は定期実行になる（U15）。S3 Lifecycle にも対応しないので、完了していないマルチパートアップロードは自分で中止する（U15）。片付けの手順は[AWS CLI の手順書](../patterns/ingest/aws-cli/README.md)、実機の結果は[2026-12-21 の記録](../benchmarks/records/2026-12-21-cross-cloud-copy-and-incomplete-upload-cleanup.md)にある | 出典なし（[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)） | 一覧、取得、書き込み、削除（1 回ずつ）。ローカルのディレクトリからの `rclone sync` 4 回。完了していないアップロード 2 件の一覧と中止（各 1 回）。cron などの定期実行は測っていない | AWS CLI、s5cmd、rclone | U15、記録 |
| E6 | 大量のファイルの並列転送 | 多数のファイルを並列に転送する | 出典なし（[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)） | s5cmd で 4 KiB を 5,000 個と 64 MiB を 20 個を既定の並列度で書き込み、NFS で件数と SHA-256 が一致（1 回、2026-12-06）。並列度を変えた比較と性能は測っていない | s5cmd、AWS CLI | 記録 |
| E7 | ほかのクラウドやストレージとの同期 | rclone で、複数のバックエンドの間を同期する | 出典なし（[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)） | rclone の一覧、取得、書き込み、削除、ローカルのディレクトリと Google Cloud Storage の公開バケット（7 ファイル）からの同期（2 種類の移行元、各 1 回。件数の多い移行と大きなファイルは測っていない） | rclone | 記録 |
| E8a | Dremio がアクセスポイントを読む | 読み取り、結果の書き戻し | 公式の想定（NetApp と、ほぼ同じ内容の Dremio 自身のブログ） | なし | なし | U11、U12 |
| E8b | Snowflake がアクセスポイントを読む | 検証 2026-05、読めた。条件は注 E8-b | 公開事例（著者の記事、1 環境） | なし | なし | U13 |
| E8c | Databricks がアクセスポイントを読む | 検証 2026-05、一部だけ読めた。条件は注 E8-c | 公開事例（著者の記事、1 環境） | なし | なし | U14 |
| E9 | ファイル転送・ストリーミング製品の利用 | File Mover Express、LucidLink Connect がアクセスポイントを使う | 出典なし（[ツールごとの確認結果の表](tool-results.md#クライアントツールの利用者の課題と-fsx-for-ontap-への集約)） | File Mover Express 1.2.0 は、ダウンロードが成功し、アップロードは `InvalidStorageClass` で失敗した（2026-12-06）。LucidLink Connect は試していない（チェックリストは利用者が記入） | 各製品 | tool-facts、U20、U21 |

E8 の 3 行は、同じ項目（検証の時期と環境、動いたこと、動かなかったこと、各社の文書での扱い）の順に書きます。区分の違いは公開された根拠の種類の違いで、製品の優劣ではありません。

- 注 E8-a（Dremio）: 検証の記述はなく、読み取りと、結果の FSx for ONTAP の S3 バケットへの書き戻しが、ブログに構成として書かれている。各社の文書での扱いは確認していない（U11、U12）。
- 注 E8-b（Snowflake）: 検証は 2026-05（Standard edition、ap-northeast-1、ONTAP 9.17.1）。ステージに `AWS_ACCESS_POINT_ARN` を指定すると読め、指定しないと LIST は通り SELECT は失敗した。検証したアクセスポイントは、ネットワーク起点がインターネットで、起点が VPC のアクセスポイントは Snowflake の SaaS から使えない（U13）。Snowflake 自身の文書では、対応構成として確認していない（U13 自身が、公式の対応構成ではないと書く）。通知を自分で作って取り込む構成（Snowflake の取り込みの仕組み）は、通知が捨てられても取り込みの状態が正常と報告しうるので、オブジェクト数と読み込んだ行数を突き合わせて監視する（U13）。
- 注 E8-c（Databricks）: 検証は 2026-05（DBR 17.3 LTS、ap-northeast-1）。Instance Profile と boto3 による直接の読み取りは、利用者が管理する VPC（Databricks の用語で customer-managed VPC）の中で、FSx for ONTAP と同じ VPC に置いた Dedicated クラスターだけで通り、Databricks が管理する VPC（VPC ピアリング）では read timeout だった。ドライバーノードだけの検証で、Spark のエグゼキューターは未検証。この経路は Unity Catalog のガバナンスの外にある（PoC 向け）。Unity Catalog の External Location は、著者の追記（2026-05-26）が、`access_point` フィールドは一般提供でなく文書から削除されており、部分的な成功は非対応の副作用と読むのが妥当、と書く。U14 の冒頭の判断表が推奨するステージング経路（FPolicy を使う構成）は、S3 Access Points 経由の書き込みを FPolicy が検知しないため使えない（U13 の 2026-09 の訂正）。各社の文書では、対応構成として確認していない。
- 外部製品へ読ませると、データの処理場所や保存場所が変わりうる。たとえば Snowflake の COPY INTO は、Snowflake が管理するストレージへの複製を作り、Cortex の cross-region inference は別リージョンへ流しうる（U13）。公式の想定は、調達の根拠にならない。

E4 のサーバー側コピーは、アクセスポイントを直接読めるサービス（Athena、Glue、Bedrock Knowledge Bases）へ渡すだけなら要りません。判断の表は、Playbook の[サーバー側コピーのユースケース](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-points-server-side-copy-use-cases.md)にあります。

## 新規と既存の利用者で最初に決めることの違い

| 観点 | 新しく使う利用者 | すでに使っている利用者 |
|---|---|---|
| 最初の問い | データをどちらに置くか（ボリュームかバケットか） | 既存のアプリを変えずに、読み手をどう足すか |
| アクセスポイントの役割 | 分析、AI、受け渡しの入口を最初から設計に入れる | 既存のボリュームに、あとから読み手の入口を付ける |
| クライアントツールの出番 | 初期投入、動作確認 | 定期ジョブ、バケットとの間の移動 |
| 先に確かめる制約 | アクセスポイントが対応する S3 操作の範囲 | 既存アプリの書き込みとアクセスポイントの読み取りの見え方 |

2 つの利用者の用途は重なります。N5 と E4 は同じ操作で、違いは、それが最初に一度だけか、運用の中で繰り返されるかです。

## アクセスポイントへ通す経路の選び方

同じデータを使う経路は、次の 5 つです。どれにも向く場面と制約があります。この表が、アクセスポイントへ通す 5 つの経路の選び方の正本です。ツールを選ぶ段階の確認項目と失敗の場面は[選び方](how-to-choose.md)が、連携先の側から見た入口は[連携先の一覧](integrations-map.md)の 3 つの入口が正本です。その 3 つは、この表の 3 つの経路（S3 API の直接利用、バケットへのコピー、NFS や SMB のマウント）に当たります。

表の「確認の状況」の「確認済み」は、実機の記録があることです。このリポジトリの記録は、[確認水準](../README.md#確認水準)の `M` です。他のリポジトリの記録は、このリポジトリで再実行していないので `M` ではなく、リンク先の区分に従います。「文書上」は公式ドキュメントにだけ書かれている（`D` に当たる）こと、「未確認」は `C` に当たります。「範囲外」は、このリポジトリが扱わないものです。

| 経路 | 向く場面 | 制約 | 確認の状況（確認済み / 文書上 / 未確認 / 範囲外） |
|---|---|---|---|
| アクセスポイントを S3 の API で直接使う | 読み手が S3 API に対応し、アクセスポイントのエイリアスか ARN を指定できる | 条件付き書き込み（`If-None-Match`）は未対応で、`aws s3 cp --no-overwrite` は失敗した（U15）。ストレージクラスは、`STANDARD` が `InvalidStorageClass` で失敗し、指定なしと `FSX_ONTAP` は成功した（そのほかは測っていない）。そのほかの上限は [Playbook の制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md) | 確認済み（このリポジトリの記録。AWS CLI、s5cmd、rclone、File Mover Express の操作、2026-11-24 から 2026-12-21） |
| ボリュームを NFS や SMB でマウントする | アプリがファイルパスを前提にする。名前の変更や追記が要る | ホストからボリュームへのネットワーク到達と、マウントの権限が要る | 確認済み（他のリポジトリの記録。Playbook の実測で、UNIX と NTFS のボリューム。SMB は workgroup の SVM と Linux の cifs クライアント）。このリポジトリの検証には含まない。詳細は[他のリポジトリで確認済みの結果](other-results.md) |
| Mountpoint for Amazon S3 や rclone mount でファイルパスとして見せる | S3 向けに組んだ Linux の計算環境（Mountpoint）や、NFS や SMB で接続できない端末（rclone mount）から使う。ファイルのパスを使うアプリには、まず「ボリュームを NFS や SMB でマウントする」の経路を検討する | 既定では上書き、追記、削除ができない。リネームは汎用バケットでは対応しない（S3 Express One Zone のみ。Mountpoint の SEMANTICS.md）。上書きを許可しない既定でも、存在確認の後に別のクライアントがアップロードすると置き換わりうる | 確認済み（このリポジトリの記録。Mountpoint は 2026-11-24 と 2026-12-06、rclone mount は 2026-12-06。[2026-11-24 の記録](../benchmarks/records/2026-11-24-client-tools-stage3.md)） |
| バケットへサーバー側コピーする | バケット側の機能が要る。または正本がバケットにある | 複製が 2 か所になる。コピーされるのは中身だけで、所有者、モード、更新時刻は、コピー先の設定とコピーした時刻になった（Playbook の実測。ファイルシステムユーザーが root の構成のみ。root 以外は測っていない）。コピーは同一リージョン内（U8）。ファイルシステム間（FSx for OpenZFS を含む）のコピーは U8 にあるが、このリポジトリの範囲外 | 確認済み（このリポジトリの記録。バケット→ボリュームを 3 ツールで 2026-11-24、ボリューム→バケットを 2026-11-27、6 GiB の両方向を 2026-12-06。ボリューム→バケットは 2027-01-01 の再実行で `AccessDenied`（[2027-01-01 の記録](../benchmarks/records/2027-01-01-ap-to-bucket-copy-recheck.md)））。Playbook にも記録がある |
| SnapMirror や AWS DataSync で複製や移行をする | ボリューム単位の複製、属性を保つ移行 | このリポジトリはクライアントツールが対象のため扱わない | 範囲外 |

軸ごとの比較は、[Mountpoint と S3 Access Points の使い分け](mountpoint-vs-s3-access-points.md)と、[選び方](how-to-choose.md)にあります。

## VPC かインターネットかのネットワーク起点の選び方

アクセスポイントを作るときに、ネットワーク起点（アクセスポイントを使える接続元）を選びます。2 つの選択肢に、向く場面と制約があります。

| 起点 | 向く場面 | 制約 | 確認の状況 |
|---|---|---|---|
| VPC | 自分の VPC の中のクライアントが使う | VPC の外から呼ぶサービス（Snowflake、AWS Transfer Family）は、この起点のアクセスポイントを使えない（U13、U9） | 確認済み（このリポジトリの検証で使った EC2 から、VPC 内で使った。VPC の外の Mac からの一覧は拒否され（2026-11-27）、Transfer Family からの一覧とアップロードも拒否された（2026-12-05）。1 構成、各操作 1 回） |
| インターネット | VPC の外から呼ぶサービスが使う | 公開の入口ではなく、IAM とアクセスポイントのポリシー、ファイルシステムユーザーの権限が制御になる。U9 は、通信が AWS のバックボーンを通ると書く。root でなく最小権限のユーザーを選ぶ。VPC の外から呼ぶサービスのために、このアクセスポイントに `aws:SourceVpc` で VPC の外を拒否するポリシーを付けると、そのサービスも拒否された（Transfer Family で確認、2026-12-06） | 確認済み（このリポジトリの記録。VPC の外の Mac と Transfer Family から操作できた。2026-11-27、2026-12-05、2026-12-06。1 構成、各操作 1 回）。U9、U13 の記述とも一致 |

## オンプレミスの S3 NAS バケットと S3 Access Points の違い

この節は、S3 NAS バケットと S3 Access Points を同じ機能として扱わないために置いています。使える操作の範囲が違います。

オンプレミスの ONTAP は、ボリュームを S3 のバケットのように見せる機能（S3 NAS バケット）を ONTAP 9.12.1 から持ちます（U2、2026-11-25 閲覧。版は変わりうるので、現行の NetApp の文書で確かめてください）。NetApp の文書が挙げる用途は次のとおりです。FSx for ONTAP の S3 Access Points とは別の機能で、同じ ONTAP の S3 の考え方がオンプレミスでどう使われてきたかの参考として置いています。公開された導入事例は、2026-11-25 の検索（NetApp の文書、技術レポート、ブログ）では見つけられませんでした。

| # | 用途 | 内容 | 根拠の区分 | 出典 |
|---|---|---|---|---|
| 1 | NAS のデータを S3 クライアントで分析する | NAS クライアントが書いたデータを、S3 クライアントが読む。分析、BI、機械学習、光学文字認識が例に挙がる | 公式の想定 | U1、U2 |
| 2 | NAS と S3 の両方で読み書きするアプリの置き場 | Spark や Kafka のように、同じデータを両方のプロトコルで読み書きできるアプリ | 公式の想定 | U2 |
| 3 | 機械学習の学習データの置き場 | 準備したデータを ONTAP の NAS バケットに置き、学習の宛先として ONTAP S3 を選ぶパイプラインの例。FSx for ONTAP での確認はない | 公式の想定 | U4 |
| 4 | NFS と S3 の二重アクセス（Cloud Volumes ONTAP） | データサイエンティストは NFS で、ほかの利用者やアプリは S3 で、同じデータを使う | 公式の想定 | U3 |

オンプレミスの ONTAP の FabricPool は、非アクティブなデータをバケットへ移す別の機能です。S3 NAS バケットは FabricPool の階層化先にできません（U2）。U1 は、FabricPool が ONTAP の通常の S3 バケットへ階層化できることを挙げています。

S3 NAS バケットは、通常のバケットの動作と違う点があります。NetApp の文書は、バージョニング、ライフサイクル、Object Lock の取得操作などを未対応とし、マルチパートアップロードは ONTAP 9.16.1 以降の条件付きで対応するとしています（U2）。FSx for ONTAP の S3 Access Points の対応範囲は別に決まっていて、Playbook の[制約ノート](https://github.com/Yoshiki0705/FSx-for-ONTAP-Adoption-Playbook/blob/4ab21687cc628d6d17ffc04811b84e813f1bdddb/docs/ja/domains/data-utilization/notes/s3-access-point-constraints.md)にあります。両者を同じ機能として扱わないでください。

## 出典一覧

閲覧日は、U16〜U28 を除いて 2026-11-25（日本時間）です。U16〜U28 は各行に書いています。U19 は欠番です。「記録」は、このリポジトリの実機の記録のうち、各行の「関連する操作の実測」の列に書いたものです。

| ID | 出典 | URL |
|---|---|---|
| U1 | NetApp: ONTAP S3 primary use cases | https://docs.netapp.com/us-en/ontap/s3-config/use-cases.html |
| U2 | NetApp: Learn about ONTAP S3 multiprotocol support | https://docs.netapp.com/us-en/ontap/s3-multiprotocol/ |
| U3 | NetApp: Solution technology（NFS と S3 の二重アクセス） | https://docs.netapp.com/us-en/netapp-solutions-ai/data-analytics/cdm-fod-solution-technology.html |
| U4 | NetApp: Solution Overview（AI パイプライン） | https://docs.netapp.com/us-en/netapp-solutions-ai/infra/ai-pipeline-solution-overview.html |
| U5 | AWS ニュースブログ: Amazon FSx for NetApp ONTAP now integrates with Amazon S3 | https://aws.amazon.com/blogs/aws/amazon-fsx-for-netapp-ontap-now-integrates-with-amazon-s3-for-seamless-data-access/ |
| U6 | FSx for ONTAP ユーザーガイド: Using access points with AWS services | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/using-access-points-with-aws-services.html |
| U7 | AWS Storage ブログ: Enable zero-copy access to AWS services on Amazon FSx for NetApp ONTAP with Amazon S3 Access Points | https://aws.amazon.com/blogs/storage/enable-zero-copy-access-to-aws-services-on-amazon-fsx-for-netapp-ontap-with-amazon-s3-access-points/ |
| U8 | AWS What's New: server-side copy between S3 buckets and FSx file systems | https://aws.amazon.com/about-aws/whats-new/2026/11/s3-access-points-server-side-copy-fsx/ | <!-- allow:naming: verbatim page title -->
| U9 | AWS Transfer Family ユーザーガイド: FSx for NetApp ONTAP | https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html |
| U10 | NetApp ブログ: Simplify data access with S3 Access Points for FSx for ONTAP | https://www.netapp.com/blog/data-access-s3-access-points-fsx-ontap/ |
| U11 | NetApp ブログ: Unlock AI insights with ONTAP and S3 access points | https://www.netapp.com/blog/ai-insights-ontap-s3-access-points-dremio/ |
| U12 | Dremio ブログ: From file systems to AI insights | https://www.dremio.com/blog/from-file-systems-to-ai-insights-dremio-cloud-amazon-fsx-for-netapp-ontap/ |
| U13 | 著者の検証記事: Snowflake と S3 Access Points | https://dev.to/aws-builders/snowflake-and-fsx-for-ontap-s3-access-points-from-access-denied-to-working-external-tables-9k8 |
| U14 | 著者の検証記事: Databricks と S3 Access Points（2026-05 の検証と 2026-05-26 の追記を含む） | https://dev.to/aws-builders/databricks-and-fsx-for-ontap-s3-access-points-a-layer-by-layer-validation-of-observed-boundaries-p4d |
| U15 | FSx for ONTAP ユーザーガイド: Access point compatibility | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/access-points-for-fsxn-object-api-support.html |
| U16 | FSx for ONTAP ユーザーガイド: Copying a file from an Amazon S3 bucket using an S3 access point（2026-12-06 に閲覧） | https://docs.aws.amazon.com/fsx/latest/ONTAPGuide/copy-object-bucket-to-ap.html |
| U17 | AWS Storage ブログ: How Mycom optimized its SaaS data fabric with Amazon S3 Access Points and Amazon FSx for NetApp ONTAP（2026-11-17 掲載、2026-12-06 に閲覧） | https://aws.amazon.com/blogs/storage/how-mycom-optimized-its-saas-data-fabric-with-amazon-s3-access-points-and-amazon-fsx-for-netapp-ontap/ |
| U18 | AWS DataSync ユーザーガイド: Where can I transfer my data with AWS DataSync?（2026-12-06 に閲覧） | https://docs.aws.amazon.com/datasync/latest/userguide/working-with-locations.html |
| U20 | awslabs/filemoverexpress の README（2026-12-06 に閲覧） | https://github.com/awslabs/filemoverexpress |
| U21 | LucidLink: LucidLink Connect Overview（2026-12-06 に閲覧） | https://support.lucidlink.com/hc/en-us/articles/49404760111757-LucidLink-Connect-Overview |
| U22 | s5cmd の README（2026-12-06 に閲覧） | https://github.com/peak/s5cmd |
| U23 | AWS Storage ブログ: Migrate data from Dropbox to Amazon S3 using Rclone（2026-12-06 に閲覧） | https://aws.amazon.com/blogs/storage/migrate-data-from-dropbox-to-amazon-s3-using-rclone/ |
| U24 | rclone の文書: rclone mount（2026-12-06 に閲覧） | https://rclone.org/commands/rclone_mount/ |
| U25 | LucidLink: LucidLink Connect FAQ（2026-12-06 に閲覧） | https://support.lucidlink.com/hc/en-us/articles/43197646290061-LucidLink-Connect-FAQ |
| U26 | LucidLink: Plans and pricing（2026-12-06 に閲覧） | https://www.lucidlink.com/pricing |
| U27 | LucidLink: Access Filespace data through an S3 proxy (gateway)（2026-12-06 に閲覧） | https://support.lucidlink.com/hc/en-us/articles/31125540936845-Access-Filespace-data-through-an-S3-proxy-gateway |
| U28 | rclone の README（2026-12-06 に閲覧） | https://github.com/rclone/rclone |
| 記録 | このリポジトリの実機確認の入口（2026-11-24。2026-12-21 までの記録は、確認結果の表の前の段落に一覧がある） | [2026-11-24-client-tools-stage3.md](../benchmarks/records/2026-11-24-client-tools-stage3.md) |
| tool-facts | このリポジトリのツールの事実確認 | [tool-facts.md](tool-facts.md) |

## 表の読み方の前提

- 表にない連携先は、未対応を意味しません。
- Snowflake と Databricks の構成は、著者の 1 環境での検証記事です。各社自身の文書が FSx for ONTAP のアクセスポイントを対応構成として載せているかは、この表では扱いません。
- 出典には、本文を開いて読んだものだけを載せています。
