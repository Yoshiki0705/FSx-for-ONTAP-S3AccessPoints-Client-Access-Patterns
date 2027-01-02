# 2026-12-05 Transfer Family と AWS CLI 2.43.2 の実機確認
🌐 **言語**: **日本語** | [English](2026-12-05-transfer-family-and-awscli-2-43-2.en.md)
> **区分**: サンプル測定です。1 構成で各操作を 1 回ずつ実行し、成否と中身のハッシュの一致だけを記録しました。性能の数値は記録していません。ID、アカウント ID、アクセスポイントのエイリアス、接続元の IP、エンドポイントの IP は伏せています。
## 環境欄
| 項目 | 記入 |
|---|---|
| benchmark_run_id | 20261205-1300 |
| 測定日 | 2026-12-05 22:15〜22:49（日本時間）。作成から撤去までの時間 |
| リージョン | ap-northeast-1 |
| FSx for ONTAP の構成 | 既存の検証用ファイルシステム（第 1 世代 `SINGLE_AZ_1`、スループットキャパシティ 128 MBps、SSD 1,024 GiB）。この検証のためだけに 20 GiB の UNIX セキュリティスタイルのボリュームを作り、撤去で削除 |
| ONTAP バージョン | 今回は読んでいない（ONTAP REST は呼んでいない）。同じファイルシステムで 2026-11-27 は 9.19.1P4、2026-11-30 の別のファイルシステムは 9.19.1P4D1 |
| S3 Access Points の設定 | ファイルシステムユーザーは UNIX の `root`。アクセスポイントのポリシーは付けない。2 つ作った。ネットワーク起点が VPC のもの（AWS CLI の測定と、Transfer Family から拒否される側）と、インターネットのもの（Transfer Family の操作） |
| クライアント | AWS CLI の測定: EC2 t3.large、Amazon Linux 2023（カーネル 6.18）、ファイルシステムと同じサブネット。SFTP の測定: 操作者の Mac の OpenSSH の `sftp`（メジャー版 10） |
| ツールと版 | AWS CLI 2.43.2（公式の zip で導入し、`PATH` の先頭の `/usr/local/bin` から呼んだ。AMI 同梱の 2.38.0 は呼んでいない）、s5cmd 2.3.0、rclone 1.76.0、Mountpoint for Amazon S3 1.25.0。Transfer Family は 2026-12-05 時点のマネージドサービス（版の概念なし） |
| オブジェクトサイズ | AWS CLI: 1 MiB、64 MiB、256 MiB（乱数）。SFTP: 1 MiB と 512 KiB（乱数） |
| 並列度 | 各ツールの既定。`sftp` は 1 接続 |
| 繰り返し回数と集計 | 各操作 1 回。集計なし |
| 測定区分 | サンプル測定 |
| Transfer Family の構成 | SFTP のみ、ドメインは S3、サービスが管理するユーザー 2 人（SSH 鍵 1 本、ホームは論理ディレクトリでアクセスポイントのエイリアスの下の接頭辞）。エンドポイントは VPC に置き、Elastic IP を付けて公開。セキュリティグループで、操作者の接続元 IP の 22 番だけを許可。サービス用の IAM ロールは、2 つのアクセスポイントの読み書きだけを許可 |
| 再現手順 | AWS CLI: [段階 3 の手順書](../stage3-runbook.md)の `stage3-setup.sh`、`stage3-measure.sh --case control`、`--case aws-cli`、`--case server-side-copy`、`stage3-export-evidence.sh`、`stage3-teardown.sh`。Transfer Family: AWS の[文書](https://docs.aws.amazon.com/transfer/latest/userguide/fsx-s3-access-points.html)の手順（エイリアスで論理ディレクトリを対応づけ）。`sftp -b` のバッチで、操作ごとに 1 回ずつ実行 |
| 後片付け | 作った資源をすべて削除し、describe で読み戻した。[後片付けの結果](#後片付けの結果)を参照 |
## AWS CLI 2.43.2 の結果
2026-11-24 の記録（AWS CLI 2.38.0）と同じケースを、同じスクリプトで実行しました。違いは AWS CLI の版と、EC2 の型（c6in.xlarge から t3.large）です。
| 操作 | 汎用バケット（対照） | アクセスポイント（エイリアス） | アクセスポイント（ARN） |
|---|---|---|---|
| `aws s3 ls`、`cp`（1 MiB と 64 MiB）、`sync`、`rm` | 成功 | 成功 | 成功 |
| 64 MiB の取得後のハッシュ | 一致 | 一致 | 一致 |
| `aws s3 cp --no-overwrite` | 成功 | 失敗。`NotImplemented`（A header you provided implies functionality that is not implemented） | 失敗。同じ |
2026-11-24 の記録の AWS CLI の結果と、成否は同じでした。`--no-overwrite` のエラー名も同じです。
サーバー側コピー（256 MiB のオブジェクトを、汎用バケットからアクセスポイントのエイリアスへ）は、次のとおりです。
| コピーの方法 | 結果 | 中身のハッシュ | 送受信バイト数（クライアントの NIC の差） |
|---|---|---|---|
| `aws s3api copy-object`（対照） | 成功 | 一致 | 25,062 |
| `aws s3 cp`（既定） | 成功 | 一致 | 268,423 |
| `aws s3 cp --copy-props none` | 成功 | 一致 | 259,528 |
| 参照: 取得して標準入力からアップロード | 成功 | 一致 | 550,255,429 |
- 送受信バイト数は、2026-11-24 の記録の基準（オブジェクトの大きさの 0.1% 未満ならデータがクライアントを通っていない）の端に当たります。256 MiB の 0.1% は 268,435 バイトで、`aws s3 cp`（既定）の 268,423 バイトはそれを 12 バイト下回ります。2026-11-24 の同じ操作は 236,963 バイトでした。
- 同じ回の `s5cmd` のコピーは成功し、ハッシュも一致しました。`rclone copyto` は、この回の `rclone` の設定ファイルが作られておらず（`didn't find section in config file`）、`InvalidStorageClass` を観測できていません。この 2 つはこの記録の対象外で、2026-11-24 と 2026-11-30 の記録を参照してください。
## Transfer Family の結果
操作ごとに `sftp -b` を 1 回実行しました。「SFTP のメッセージ」は、クライアントが表示した内容です。サービスの裏で S3 API がどのエラーを返したかは、CloudTrail を読んでいないので確認していません。
アクセスポイント（インターネット起点、ユーザー 1）
| 操作 | `sftp` の終了コード | 結果と SFTP のメッセージ |
|---|---|---|
| ルートの一覧 | 0 | 成功 |
| 1 MiB のアップロード（`put`） | 0 | 成功 |
| 取得（`get`） | 0 | 成功。SHA-256 が元と一致 |
| リネーム（`rename`） | 1 | 失敗。`Operation unsupported` |
| 一時名でアップロードしてからリネーム（`put` して `rename`） | 1 | `put` は成功して一時名のファイルが残り、`rename` が `Operation unsupported` で失敗 |
| 512 KiB のアップロードの後、残りを追記（`reput`） | 1 | 失敗。`dest open ... Operation unsupported`。追記の前の 512 KiB のファイルはそのまま |
| ディレクトリの作成と削除（`mkdir`、`rmdir`） | 0 | 成功 |
| 別名でのアップロード（`put`） | 0 | 成功 |
| 既存のキーへの上書き（`put`） | 0 | 成功。取得し直した中身のハッシュは、新しい中身と一致 |
| 削除（`rm`） | 0 | 成功 |
アクセスポイント（ネットワーク起点が VPC、ユーザー 2）
| 操作 | `sftp` の終了コード | 結果と SFTP のメッセージ |
|---|---|---|
| ルートの一覧 | 0 | `readdir("/"): Permission denied`（コマンドの終了コードは 0） |
| 1 MiB のアップロード（`put`） | 1 | 失敗。`dest open ... Permission denied` |
## 結果と考察
- AWS CLI は、2.38.0 から 2.43.2 に進んでも、測った範囲（一覧、アップロード、取得、同期、削除、`--no-overwrite`、サーバー側コピー）の成否が変わりませんでした。測っていない版は、2.39.0 から 2.42.x です。
- Transfer Family を通した SFTP では、アップロード、取得、削除、ディレクトリの作成、既存のキーへの上書きができました。リネーム、一時名のアップロードからのリネーム、追記は、`Operation unsupported` で失敗しました。AWS の Transfer Family の文書が「リネームと追記は対応しない」と書く内容と、同じ結果です。
- ネットワーク起点が VPC のアクセスポイントは、Transfer Family のユーザーからは一覧もアップロードも `Permission denied` でした。文書が「VPC 起点は Transfer Family の要求を拒否する」と書く内容と同じ結果です。
- 一時名でアップロードする SFTP クライアントは、リネームで失敗し、一時名のファイルがボリュームに残ります。AWS の文書は、WinSCP の一時名のアップロードの無効化を求めています。ここでは WinSCP を使っていません。
## 測っていないこと
- Transfer Family で 5 GiB 以上のアップロードをしたときの動作。2026-12-06 に 5.5 GiB で 1 回測り、成功した（[記録](2026-12-06-unmeasured-items-recheck.md)）。
- FTP、FTPS、AD の認証、カスタムの ID プロバイダ。
- WinSCP などの他の SFTP クライアント。
- 並列の転送、性能、所要時間。
- サービスの裏で S3 API が返したエラー（CloudTrail を読んでいない）。
- ONTAP のバージョン（今回は読んでいない）。
- AWS CLI 2.39.0 から 2.42.x。
## 後片付けの結果
撤去の前に、クライアントのログ、ハッシュ、送受信バイト数、各リソースの describe の出力を、非公開の退避先に移しました（37 ファイル）。SFTP のログと一時的な SSH 鍵は、操作者の Mac に置き、鍵は撤去の後に削除しました。撤去は、Transfer Family 側が 22:26 から、残りが 22:45〜22:49（日本時間）です。各リソースを describe で読み戻しました。
| リソース | 読み戻し |
|---|---|
| Transfer Family のユーザー 2 人とサーバー | `ResourceNotFoundException`（サーバー）。一覧は 0 件 |
| Elastic IP | `InvalidAllocationID.NotFound` |
| セキュリティグループ | `InvalidGroup.NotFound` |
| Transfer Family 用の IAM ロール | `NoSuchEntity` |
| S3 Access Points（2 つ） | 一覧で `s3apbench-20261205` の名前は 0 件 |
| 検証専用のボリューム | `VolumeNotFound` |
| EC2 | `terminated` |
| クライアント用の IAM ロールとインスタンスプロファイル | `NoSuchEntity` |
| S3 バケット | 404 |
タグ（`Run=20261205-1300`）の検索では、終了済みの EC2 が 1 件だけ残って見えました。終了したインスタンスは、しばらくタグ検索に残ります。

## 追記（2026-12-24）: 生ログからの追記

上の本文が書いていない AWS CLI 2.43.2 のデバッグログの内容を、非公開の退避先にあるクライアントのログ（公開していません）から足します。本文の測定結果は変えていません。各項目は 1 回の実行です。

| 項目 | 条件 | 確かめた内容 |
|---|---|---|
| 64 MiB の送信が使った転送クライアント | AWS CLI 2.43.2。`aws s3 cp --debug` で 64 MiB を、汎用バケット、アクセスポイントのエイリアス、ARN の 3 つへ各 1 回 | 3 つとも `Auto resolved s3 transfer client to: crt`。デバッグログの `PutObject` の要求は各 1 回で、`CreateMultipartUpload` と `UploadPart` の要求はない。パートの数は、このログからは分からない。本文の 2.38.0 の「8 パート」は、2.43.2 では確かめていない |
| `--no-overwrite` の要求とエラー（アクセスポイント） | AWS CLI 2.43.2。1 MiB のファイルを、直前の `cp` で作成済みのキーへ。エイリアスと ARN で各 1 回 | `PUT /awscli/1m.bin` に `If-None-Match: *`。応答は `NotImplemented`（`A header you provided implies functionality that is not implemented`）。CLI の出力は `upload failed: ... An error occurred (NotImplemented) when calling the PutObject operation: A header you provided implies functionality that is not implemented` |
| `--no-overwrite` の応答（汎用バケット） | 同じ条件で汎用バケットへ 1 回 | 同じ `If-None-Match: *` を送り、HTTP 412 の `PreconditionFailed`（`At least one of the pre-conditions you specified did not hold`、`Condition` は `If-None-Match`）。CLI のデバッグログに `warning: Skipping file <ローカルのパス> as it already exists on s3://<バケット>/awscli/1m.bin`。コマンドの終了コードは 0。本文の表の汎用バケットの「成功」は、既存のキーを飛ばした結果です |

- アクセスポイントが `NotImplemented` を返すのは、`If-None-Match: *` を付けた `PutObject` です。汎用バケットへの同じ要求は、キーが既にあるため HTTP 412 になり、AWS CLI は既存のキーを飛ばして終了コード 0 で終わりました。
